/*
 * w511_avtest: decode an MP4's H.264 track through the bundle's libavcodec
 * the way Firefox does (avcodec_find_decoder(AV_CODEC_ID_H264)'s first
 * match, send_packet/receive_frame, default get_buffer2) and report which
 * path ran (Wave511 hardware or software), frames, fps and the FNV-1a 32
 * checksums of frame 0's Y, U and V planes (row order, display size, the
 * same sums as wave511_h264_test --stream).
 *
 * Copyright (c) 2026 The Beacon Project
 * SPDX-License-Identifier: LGPL-2.1-or-later
 *
 * This program is free software; you can redistribute it and/or modify it
 * under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation; either version 2.1 of the License, or (at
 * your option) any later version. It is distributed WITHOUT ANY WARRANTY.
 *
 * Usage: w511_avtest [--frames N] [--sw] [--threads N] [--seek-at N]
 *                    [--yuv-out file] [-v] clip.mp4
 *   --sw         pass force_sw=1 (software inside h264_wave511)
 *   --seek-at N  after N frames seek back to 0 and avcodec_flush_buffers()
 *                (exercises WAVE511_STREAM_FLUSH), then decode on
 *   --yuv-out    write frame 0 as tightly packed I420
 * Exit 0 when at least one frame was decoded and no call failed.
 */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/cpu.h>
#include <libavutil/opt.h>
#include <libavutil/time.h>

static int sVerbose;
static int sFailovers;

static uint32_t fnv1a(uint32_t h, const uint8_t *p, size_t n)
{
    for (size_t i = 0; i < n; i++)
        h = (h ^ p[i]) * 0x01000193u;
    return h;
}

static uint32_t plane_sum(const uint8_t *p, int stride, int w, int h)
{
    uint32_t s = 0x811c9dc5u;
    for (int y = 0; y < h; y++)
        s = fnv1a(s, p + (size_t)y * stride, w);
    return s;
}

static void log_cb(void *avcl, int level, const char *fmt, va_list vl)
{
    char line[1024];
    int print = 1;
    static int prefix = 1;

    av_log_format_line(avcl, level, fmt, vl, line, sizeof(line), &prefix);
    if (strstr(line, "switching to software"))
        sFailovers++;
    if (!strstr(line, "Wave511") && level > AV_LOG_WARNING && !sVerbose)
        print = 0;
    if (level > AV_LOG_VERBOSE && !sVerbose)
        print = 0;
    if (print)
        fprintf(stderr, "[av] %s", line);
}

static int64_t opt_int(AVCodecContext *c, const char *name)
{
    int64_t v = -1;
    if (av_opt_get_int(c, name, AV_OPT_SEARCH_CHILDREN, &v) < 0)
        return -1;
    return v;
}

int main(int argc, char **argv)
{
    const char *path = NULL, *yuvOut = NULL;
    int maxFrames = 0, forceSw = 0, threads = 0, seekAt = -1;
    AVFormatContext *fmt = NULL;
    AVCodecContext *c = NULL;
    const AVCodec *codec;
    AVDictionary *opts = NULL;
    AVPacket *pkt;
    AVFrame *frame;
    int stream, ret, frames = 0, errors = 0, eagainOnSend = 0, eof = 0;
    int seeked = 0, ptsBack = 0;
    int64_t lastPts = AV_NOPTS_VALUE, t0, t1, hwStart;
    uint32_t sumY = 0, sumU = 0, sumV = 0;
    int w0 = 0, h0 = 0;

    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--frames") && i + 1 < argc)
            maxFrames = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--threads") && i + 1 < argc)
            threads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--seek-at") && i + 1 < argc)
            seekAt = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--yuv-out") && i + 1 < argc)
            yuvOut = argv[++i];
        else if (!strcmp(argv[i], "--sw"))
            forceSw = 1;
        else if (!strcmp(argv[i], "-v"))
            sVerbose = 1;
        else if (argv[i][0] != '-')
            path = argv[i];
        else {
            fprintf(stderr, "unknown option %s\n", argv[i]);
            return 2;
        }
    }
    if (!path) {
        fprintf(stderr, "usage: %s [--frames N] [--sw] [--threads N] "
                "[--seek-at N] [--yuv-out f] [-v] clip.mp4\n", argv[0]);
        return 2;
    }

    av_log_set_level(sVerbose ? AV_LOG_DEBUG : AV_LOG_VERBOSE);
    av_log_set_callback(log_cb);
    printf("libavcodec %s, libavformat %s\n", av_version_info(),
           LIBAVFORMAT_IDENT);

    if ((ret = avformat_open_input(&fmt, path, NULL, NULL)) < 0 ||
        (ret = avformat_find_stream_info(fmt, NULL)) < 0) {
        fprintf(stderr, "%s: %s\n", path, av_err2str(ret));
        return 1;
    }
    stream = av_find_best_stream(fmt, AVMEDIA_TYPE_VIDEO, -1, -1, NULL, 0);
    if (stream < 0 || fmt->streams[stream]->codecpar->codec_id != AV_CODEC_ID_H264) {
        fprintf(stderr, "%s: no H.264 video stream\n", path);
        return 1;
    }

    /* Firefox (FindSoftwareAVCodec) takes the first non-HARDWARE H.264
     * decoder in av_codec_iterate() order; for this library that is the
     * same codec avcodec_find_decoder() returns. */
    codec = avcodec_find_decoder(AV_CODEC_ID_H264);
    if (!codec) {
        fprintf(stderr, "no H.264 decoder\n");
        return 1;
    }
    printf("decoder: %s (%s), caps 0x%x%s\n", codec->name,
           codec->long_name ? codec->long_name : "", codec->capabilities,
           (codec->capabilities & AV_CODEC_CAP_HARDWARE) ? " HARDWARE" : "");

    c = avcodec_alloc_context3(codec);
    if (!c)
        return 1;
    avcodec_parameters_to_context(c, fmt->streams[stream]->codecpar);
    c->pkt_timebase = fmt->streams[stream]->time_base;
    /* Firefox: thread_count 1..8 from the CPU count, slice + frame threads,
     * get_buffer2 left to FFmpeg's default here (no shm textures). */
    c->thread_count = threads > 0 ? threads : FFMIN(FFMAX(av_cpu_count(), 1), 8);
    c->thread_type = FF_THREAD_SLICE | FF_THREAD_FRAME;
    if (forceSw)
        av_dict_set(&opts, "force_sw", "1", 0);

    t0 = av_gettime_relative();
    ret = avcodec_open2(c, codec, &opts);
    av_dict_free(&opts);
    if (ret < 0) {
        fprintf(stderr, "avcodec_open2: %s\n", av_err2str(ret));
        return 1;
    }
    hwStart = opt_int(c, "hw_active");
    printf("open: %.1f ms, path at open: %s\n",
           (av_gettime_relative() - t0) / 1000.0,
           hwStart == 1 ? "hardware" : hwStart == 0 ? "software" :
           "n/a (not h264_wave511)");

    pkt = av_packet_alloc();
    frame = av_frame_alloc();
    t0 = av_gettime_relative();
    while (!eof && (maxFrames <= 0 || frames < maxFrames)) {
        int sendRet;
        ret = av_read_frame(fmt, pkt);
        if (ret < 0) {
            sendRet = avcodec_send_packet(c, NULL);     /* drain */
            eof = 1;
        } else if (pkt->stream_index != stream) {
            av_packet_unref(pkt);
            continue;
        } else {
            sendRet = avcodec_send_packet(c, pkt);
            av_packet_unref(pkt);
        }
        if (sendRet == AVERROR(EAGAIN)) {
            eagainOnSend++;     /* Firefox counts this as a decode error */
            errors++;
        } else if (sendRet < 0 && sendRet != AVERROR_EOF) {
            fprintf(stderr, "send_packet: %s\n", av_err2str(sendRet));
            errors++;
        }

        for (;;) {
            ret = avcodec_receive_frame(c, frame);
            if (ret == AVERROR(EAGAIN) || ret == AVERROR_EOF)
                break;
            if (ret < 0) {
                fprintf(stderr, "receive_frame: %s (frame %d)\n",
                        av_err2str(ret), frames);
                errors++;
                break;
            }
            if (frame->format != AV_PIX_FMT_YUV420P) {
                fprintf(stderr, "frame %d: format %d, not yuv420p\n",
                        frames, frame->format);
                errors++;
            }
            if (frames == 0 && !seeked) {
                int cw = (frame->width + 1) / 2, ch = (frame->height + 1) / 2;
                w0 = frame->width;
                h0 = frame->height;
                sumY = plane_sum(frame->data[0], frame->linesize[0], w0, h0);
                sumU = plane_sum(frame->data[1], frame->linesize[1], cw, ch);
                sumV = plane_sum(frame->data[2], frame->linesize[2], cw, ch);
                if (yuvOut) {
                    FILE *f = fopen(yuvOut, "wb");
                    for (int p = 0; f && p < 3; p++) {
                        int pw = p ? cw : w0, ph = p ? ch : h0;
                        for (int y = 0; y < ph; y++)
                            fwrite(frame->data[p] + (size_t)y * frame->linesize[p],
                                   1, pw, f);
                    }
                    if (f)
                        fclose(f);
                }
            }
            if (frame->pts != AV_NOPTS_VALUE) {
                if (lastPts != AV_NOPTS_VALUE && frame->pts <= lastPts)
                    ptsBack++;
                lastPts = frame->pts;
            }
            if (sVerbose)
                printf("frame %d pts %"PRId64" key %d %dx%d\n", frames,
                       frame->pts, frame->key_frame, frame->width, frame->height);
            frames++;
            av_frame_unref(frame);
        }

        if (seekAt >= 0 && !seeked && frames >= seekAt && !eof) {
            seeked = 1;
            printf("seek to 0 after %d frames\n", frames);
            av_seek_frame(fmt, stream, 0, AVSEEK_FLAG_BACKWARD);
            avcodec_flush_buffers(c);
            lastPts = AV_NOPTS_VALUE;
        }
    }
    t1 = av_gettime_relative();

    {
        int64_t hwNow = opt_int(c, "hw_active"), hwFrames = opt_int(c, "hw_frames");
        const char *p;
        if (hwStart < 0)
            p = "software (stock decoder, no h264_wave511)";
        else if (hwStart == 1 && hwNow == 1)
            p = "hardware";
        else if (hwStart == 1)
            p = "hardware, then software (failover)";
        else
            p = "software";
        printf("path: %s\n", p);
        printf("hw frames: %"PRId64", failovers logged: %d\n", hwFrames, sFailovers);
    }
    printf("frames: %d in %.3f s = %.2f fps%s\n", frames, (t1 - t0) / 1e6,
           t1 > t0 ? frames * 1e6 / (t1 - t0) : 0.0, seeked ? " (with seek)" : "");
    printf("frame 0: %dx%d fnv1a Y 0x%08x U 0x%08x V 0x%08x\n", w0, h0,
           sumY, sumU, sumV);
    printf("errors: %d (EAGAIN on send: %d), pts going back: %d\n", errors,
           eagainOnSend, ptsBack);

    av_frame_free(&frame);
    av_packet_free(&pkt);
    avcodec_free_context(&c);
    avformat_close_input(&fmt);
    return (frames > 0 && errors == 0) ? 0 : 1;
}
