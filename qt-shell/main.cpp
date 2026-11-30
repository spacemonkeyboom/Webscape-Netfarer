// SPDX-License-Identifier: MIT
// Webscape Netfarer: Beacon's playful late-1990s browser shell (with tabs).
// Compact (Chromium-style) mode is the default; View > Classic gives the
// big labelled toolbar. This first version shows pages with QTextBrowser as a
// stand-in; the Chromium engine (Qt 6 WebEngine) replaces PageView later.
// Not affiliated with Netscape. All artwork by Grok (see art/credit_log.txt).

#include <QtWidgets>
#include <QtNetwork>

static const char* kHome = "netfarer:home";

static QString
homeHtml()
{
	return QStringLiteral(
		"<html><body style='margin:0;font-family:sans-serif'>"
		"<table width='100%' cellpadding='16' bgcolor='#003262'><tr>"
		"<td width='96'><img src='qrc:/art/emblem_still.png' width='96' height='96'></td>"
		"<td><font color='white' size='6'><b>Welcome to Webscape Netfarer</b></font><br>"
		"<font color='#bed2ff'>The Beacon web browser &middot; tabs &middot; "
		"Chromium engine coming with Qt 6 WebEngine</font></td></tr></table>"
		"<div style='margin:20px'><h2 style='color:#003262'>What's New in Beacon</h2>"
		"<ul><li>OpenGL and QML run on the Orange Pi RV</li>"
		"<li>Network time at startup, then pick your time zone</li>"
		"<li>This browser: an early preview (simple page viewer for now)</li></ul>"
		"<p><a href='https://github.com/spacemonkeyboom/Beacon-OS'>Beacon on GitHub</a><br>"
		"<a href='https://github.com/spacemonkeyboom/Beacon-OS/releases'>Release notes</a></p>"
		"<p style='color:#777'><small>Webscape Netfarer is not affiliated with "
		"Netscape. Artwork made with Grok.</small></p></div></body></html>");
}


// #pragma mark - PageView


class PageView : public QTextBrowser {
	Q_OBJECT
public:
	PageView(QNetworkAccessManager* net, QWidget* parent = nullptr)
		: QTextBrowser(parent), fNet(net)
	{
		setOpenLinks(false);
		connect(this, &QTextBrowser::anchorClicked, this,
			[this](const QUrl& url) { Load(fUrl.resolved(url)); });
	}

	void Load(const QUrl& url, bool addHistory = true)
	{
		if (addHistory && fUrl.isValid()) {
			fBack.push(fUrl);
			fForward.clear();
		}
		fUrl = url;
		emit urlChanged(url);
		if (url.toString() == kHome) {
			setHtml(homeHtml());
			emit titleChanged(tr("Beacon Home"));
			emit loadFinished();
			return;
		}
		Stop();
		emit loadStarted();
		QNetworkRequest request(url);
		request.setAttribute(QNetworkRequest::RedirectPolicyAttribute,
			QNetworkRequest::NoLessSafeRedirectPolicy);
		request.setHeader(QNetworkRequest::UserAgentHeader,
			"Mozilla/5.0 (Haiku; riscv64) WebscapeNetfarer/0.1");
		fReply = fNet->get(request);
		connect(fReply, &QNetworkReply::downloadProgress, this,
			[this](qint64 got, qint64 total) {
				emit progress(total > 0 ? int(got * 100 / total) : -1);
			});
		connect(fReply, &QNetworkReply::finished, this, &PageView::_Finished);
	}

	void Stop()
	{
		if (fReply != nullptr) {
			fReply->disconnect(this);
			fReply->abort();
			fReply->deleteLater();
			fReply = nullptr;
			emit loadFinished();
		}
	}

	void Back() { if (!fBack.isEmpty()) { fForward.push(fUrl); Load(fBack.pop(), false); } }
	void Forward() { if (!fForward.isEmpty()) { fBack.push(fUrl); Load(fForward.pop(), false); } }
	void Reload() { Load(fUrl, false); }
	bool CanBack() const { return !fBack.isEmpty(); }
	bool CanForward() const { return !fForward.isEmpty(); }
	QUrl Url() const { return fUrl; }
	QString Title() const { return fTitle; }

signals:
	void urlChanged(const QUrl&);
	void titleChanged(const QString&);
	void loadStarted();
	void loadFinished();
	void progress(int percent);

private:
	void _Finished()
	{
		QNetworkReply* reply = fReply;
		fReply = nullptr;
		reply->deleteLater();
		if (reply->url() != fUrl) {
			fUrl = reply->url();
			emit urlChanged(fUrl);
		}
		if (reply->error() != QNetworkReply::NoError) {
			setHtml(QStringLiteral("<h2>Netfarer could not load this page</h2><p>%1</p>")
				.arg(reply->errorString().toHtmlEscaped()));
			fTitle = tr("Error");
		} else {
			QByteArray data = reply->readAll();
			QString type = reply->header(QNetworkRequest::ContentTypeHeader).toString();
			if (type.startsWith("text/plain"))
				setPlainText(QString::fromUtf8(data));
			else
				setHtml(QString::fromUtf8(data));
			fTitle = documentTitle().isEmpty() ? fUrl.host() : documentTitle();
		}
		emit titleChanged(fTitle);
		emit loadFinished();
	}

	QVariant loadResource(int type, const QUrl& name) override
	{
		if (name.scheme() == "qrc")
			return QTextBrowser::loadResource(type, name);
		return QVariant();	// no remote images in the stand-in viewer
	}

	QNetworkAccessManager* fNet;
	QNetworkReply* fReply = nullptr;
	QUrl fUrl;
	QString fTitle;
	QStack<QUrl> fBack, fForward;
};


// #pragma mark - BrowserWindow


class BrowserWindow : public QMainWindow {
	Q_OBJECT
public:
	BrowserWindow()
	{
		setWindowTitle("Webscape Netfarer");
		resize(960, 680);
		fNet = new QNetworkAccessManager(this);

		QWidget* central = new QWidget;
		fLayout = new QVBoxLayout(central);
		fLayout->setContentsMargins(0, 0, 0, 0);
		fLayout->setSpacing(0);
		setCentralWidget(central);

		_BuildActions();
		_BuildMenus();
		_BuildCompactBar();
		_BuildClassicBars();

		fTabs = new QTabBar;
		fTabs->setTabsClosable(true);
		fTabs->setMovable(true);
		fTabs->setExpanding(false);
		fTabs->setDocumentMode(true);
		connect(fTabs, &QTabBar::currentChanged, this, &BrowserWindow::_TabChanged);
		connect(fTabs, &QTabBar::tabCloseRequested, this, &BrowserWindow::_CloseTab);
		fNewTabButton = new QToolButton;
		fNewTabButton->setIcon(QIcon(":/art/newtab.png"));
		fNewTabButton->setAutoRaise(true);
		fNewTabButton->setToolTip(tr("New tab"));
		connect(fNewTabButton, &QToolButton::clicked, this, [this] { NewTab(); });
		fTabRow = new QWidget;
		auto* tabLayout = new QHBoxLayout(fTabRow);
		tabLayout->setContentsMargins(4, 2, 4, 0);
		tabLayout->addWidget(fTabs);
		tabLayout->addWidget(fNewTabButton);
		tabLayout->addStretch();

		fPages = new QStackedWidget;
		fBubble = new QLabel(fPages);
		fBubble->setAutoFillBackground(true);
		fBubble->setFrameStyle(QFrame::Box | QFrame::Plain);
		fBubble->setMargin(3);
		fBubble->hide();

		fProgress = new QProgressBar;
		fProgress->setMaximumWidth(150);
		fProgress->setMaximumHeight(14);
		fProgress->setTextVisible(false);
		fStatusLock = new QLabel;
		fStatusLock->setPixmap(QPixmap(":/art/security.png").scaled(14, 14,
			Qt::KeepAspectRatio, Qt::SmoothTransformation));
		statusBar()->addWidget(fStatusLock);
		statusBar()->addWidget(fProgress);

		QSettings settings;
		_SetCompact(settings.value("compact", true).toBool());
		fGlobe->setChecked(settings.value("globe", true).toBool());
		connect(fGlobe, &QAction::toggled, this, &BrowserWindow::_SetGlobe);
		_SetGlobe(fGlobe->isChecked());
		NewTab(QUrl(kHome));
	}

	PageView* NewTab(const QUrl& url = QUrl(kHome))
	{
		PageView* page = new PageView(fNet);
		fPages->addWidget(page);
		int index;
		{
			// addTab() may emit currentChanged before the tab has its page.
			QSignalBlocker block(fTabs);
			index = fTabs->addTab(QIcon(":/art/emblem_still.png"), tr("New Tab"));
			fTabs->setTabData(index, QVariant::fromValue((void*)page));
		}
		connect(page, &PageView::titleChanged, this, [this, page](const QString& t) {
			int i = _IndexOf(page);
			if (i >= 0) {
				fTabs->setTabText(i, t.left(28));
				fTabs->setTabToolTip(i, t);
			}
			if (page == _Current())
				setWindowTitle(t + " - Webscape Netfarer");
		});
		connect(page, &PageView::urlChanged, this, [this, page](const QUrl& u) {
			if (page == _Current())
				_ShowUrl(u);
		});
		connect(page, &PageView::loadStarted, this, [this, page] {
			if (page == _Current()) _SetLoading(true);
		});
		connect(page, &PageView::loadFinished, this, [this, page] {
			if (page == _Current()) _SetLoading(false);
		});
		connect(page, &PageView::progress, this, [this, page](int p) {
			if (page == _Current()) {
				fProgress->setRange(0, p < 0 ? 0 : 100);
				if (p >= 0) fProgress->setValue(p);
			}
		});
		connect(page, QOverload<const QUrl&>::of(&QTextBrowser::highlighted), this,
			[this](const QUrl& link) { _ShowStatus(link.toString()); });
		if (fTabs->currentIndex() == index)
			_TabChanged(index);
		else
			fTabs->setCurrentIndex(index);
		page->Load(url);
		return page;
	}

protected:
	void resizeEvent(QResizeEvent* event) override
	{
		QMainWindow::resizeEvent(event);
		_PlaceBubble();
	}

private:
	QAction* _Act(const QString& text, const char* icon, QKeySequence key = {})
	{
		QAction* a = new QAction(QIcon(QString(":/art/%1.png").arg(icon)), text, this);
		if (!key.isEmpty())
			a->setShortcut(key);
		return a;
	}

	void _BuildActions()
	{
		fBack = _Act(tr("Back"), "back", QKeySequence::Back);
		fForward = _Act(tr("Forward"), "forward", QKeySequence::Forward);
		fReload = _Act(tr("Reload"), "reload", QKeySequence::Refresh);
		fHome = _Act(tr("Home"), "home");
		fSearch = _Act(tr("Search"), "search");
		fNetfarer = _Act(tr("Netfarer"), "netfarer");
		fPrint = _Act(tr("Print"), "print", QKeySequence::Print);
		fSecurity = _Act(tr("Security"), "security");
		fStop = _Act(tr("Stop"), "stop", Qt::Key_Escape);
		fNewTab = _Act(tr("New Tab"), "newtab", QKeySequence::AddTab);
		fCompact = new QAction(tr("Compact"), this);
		fCompact->setCheckable(true);
		fCompact->setShortcut(Qt::CTRL | Qt::SHIFT | Qt::Key_C);
		fGlobe = new QAction(tr("Webscape globe"), this);
		fGlobe->setCheckable(true);
		fGlobe->setStatusTip(tr("Show a small spinning globe while a page loads."));

		connect(fBack, &QAction::triggered, this, [this] { _Current()->Back(); });
		connect(fForward, &QAction::triggered, this, [this] { _Current()->Forward(); });
		connect(fReload, &QAction::triggered, this, [this] { _Current()->Reload(); });
		connect(fHome, &QAction::triggered, this, [this] { _Current()->Load(QUrl(kHome)); });
		connect(fSearch, &QAction::triggered, this, [this] {
			_Current()->Load(QUrl("https://html.duckduckgo.com/html/"));
		});
		connect(fNetfarer, &QAction::triggered, this, [this] {
			_Current()->Load(QUrl("https://github.com/spacemonkeyboom/Beacon-OS"));
		});
		connect(fStop, &QAction::triggered, this, [this] { _Current()->Stop(); });
		connect(fNewTab, &QAction::triggered, this, [this] { NewTab(); });
		connect(fCompact, &QAction::toggled, this, &BrowserWindow::_SetCompact);
		connect(fPrint, &QAction::triggered, this, [this] {
			QMessageBox::information(this, tr("Print"), tr("Printing comes later."));
		});
		connect(fSecurity, &QAction::triggered, this, [this] {
			QUrl u = _Current()->Url();
			QMessageBox::information(this, tr("Security"),
				u.scheme() == "https" ? tr("This page was loaded over an "
					"encrypted connection (HTTPS).") : tr("This page is not encrypted."));
		});
	}

	void _BuildMenus()
	{
		fMenu = new QMenu(this);
		QMenu* file = menuBar()->addMenu(tr("&File"));
		file->addAction(fNewTab);
		file->addAction(tr("Close Tab"), this, [this] { _CloseTab(fTabs->currentIndex()); },
			QKeySequence::Close);
		file->addSeparator();
		file->addAction(fPrint);
		file->addAction(tr("Quit"), qApp, &QApplication::quit, QKeySequence::Quit);
		QMenu* view = menuBar()->addMenu(tr("&View"));
		view->addAction(fCompact);
		view->addAction(fGlobe);
		view->addAction(fReload);
		view->addAction(fStop);
		QMenu* go = menuBar()->addMenu(tr("&Go"));
		go->addAction(fBack);
		go->addAction(fForward);
		go->addAction(fHome);
		go->addAction(fSearch);
		QMenu* help = menuBar()->addMenu(tr("&Help"));
		help->addAction(tr("About Webscape Netfarer"), this, &BrowserWindow::_About);

		for (QMenu* m : {file, view, go, help})
			fMenu->addMenu(m);
	}

	void _BuildCompactBar()
	{
		fCompactBar = new QWidget;
		// Compact mode uses the system (Haiku) colours; the blue theme is
		// for Classic view only.
		auto* row = new QHBoxLayout(fCompactBar);
		row->setContentsMargins(8, 4, 8, 4);
		for (QAction* a : {fBack, fForward, fReload, fHome}) {
			auto* b = new QToolButton;
			b->setDefaultAction(a);
			b->setAutoRaise(true);
			b->setIconSize(QSize(22, 22));
			row->addWidget(b);
		}
		fAddress = new QLineEdit;
		connect(fAddress, &QLineEdit::returnPressed, this, &BrowserWindow::_Go);
		fAddressHost = new QHBoxLayout;
		fAddressHost->addWidget(fAddress);
		row->addLayout(fAddressHost, 1);

		fMiniEmblem = new QLabel;
		fMiniMovie = new QMovie(":/art/globe.gif", QByteArray(), this);
		fMiniMovie->setScaledSize(QSize(24, 24));
		fMiniEmblem->setToolTip(tr("Webscape globe"));
		fMiniEmblem->setMovie(fMiniMovie);
		fMiniMovie->jumpToFrame(0);
		row->addWidget(fMiniEmblem);

		auto* menuButton = new QToolButton;
		menuButton->setText(QString::fromUtf8("⋮"));
		menuButton->setAutoRaise(true);
		menuButton->setMenu(fMenu);
		menuButton->setPopupMode(QToolButton::InstantPopup);
		row->addWidget(menuButton);
	}

	void _BuildClassicBars()
	{
		fToolBar = new QToolBar(tr("Navigation"));
		fToolBar->setMovable(false);
		fToolBar->setIconSize(QSize(34, 34));
		fToolBar->setToolButtonStyle(Qt::ToolButtonTextUnderIcon);
		fToolBar->setStyleSheet("QToolBar{background:qlineargradient(x1:0,y1:0,x2:0,"
			"y2:1,stop:0 #d6e2f5,stop:1 #b4c8e8);border:0}"
			"QToolButton{color:#003262;font-size:11px;min-width:52px}");
		for (QAction* a : {fBack, fForward, fReload, fHome, fSearch, fNetfarer,
				fPrint, fSecurity, fStop})
			fToolBar->addAction(a);
		QWidget* spacer = new QWidget;
		spacer->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Preferred);
		fToolBar->addWidget(spacer);
		fBigEmblem = new QLabel;
		fBigEmblem->setStyleSheet("background:#003262;border:2px inset #6080b0;padding:1px");
		fBigMovie = new QMovie(":/art/emblem.gif", QByteArray(), this);
		fBigMovie->setScaledSize(QSize(54, 54));
		fBigEmblem->setMovie(fBigMovie);
		fBigMovie->jumpToFrame(0);
		fToolBar->addWidget(fBigEmblem);

		fLocationRow = new QWidget;
		fLocationRow->setObjectName("locationRow");
		fLocationRow->setStyleSheet("#locationRow{background:#d6e2f5}");
		auto* row = new QHBoxLayout(fLocationRow);
		row->setContentsMargins(8, 3, 8, 3);
		auto* bookmarks = new QLabel(tr("<b>Bookmarks</b>"));
		auto* location = new QLabel(tr("<b>Location:</b>"));
		bookmarks->setStyleSheet("color:#003262");
		location->setStyleSheet("color:#003262");
		row->addWidget(bookmarks);
		row->addSpacing(12);
		row->addWidget(location);
		fClassicAddressHost = new QHBoxLayout;
		row->addLayout(fClassicAddressHost, 1);
	}

	void _SetCompact(bool compact)
	{
		fIsCompact = compact;
		QSignalBlocker block(fCompact);
		fCompact->setChecked(compact);
		QSettings().setValue("compact", compact);

		// Rebuild the vertical order: compact = tabs, bar, page;
		// classic = toolbar, location, tabs, page.
		while (fLayout->count() > 0)
			fLayout->takeAt(0);
		removeToolBar(fToolBar);
		if (compact) {
			fAddressHost->addWidget(fAddress);
			// System colours in Compact mode (user, 2026-11-25).
			fAddress->setStyleSheet(QString());
			fTabRow->setStyleSheet(QString());
			fLayout->addWidget(fTabRow);
			fLayout->addWidget(fCompactBar);
			fCompactBar->show();
			fLocationRow->hide();
			menuBar()->hide();
			statusBar()->hide();
		} else {
			fClassicAddressHost->addWidget(fAddress);
			fAddress->setStyleSheet("QLineEdit{border:2px inset #a0a0a0;"
				"padding:2px 4px;background:white}");
			fTabRow->setStyleSheet("QWidget{background:#d6e2f5}"
				"QTabBar::tab{background:#c4d4ee;color:#003262;padding:5px 12px;"
				"border:1px solid #a0b4d8;border-bottom:0;border-top-left-radius:7px;"
				"border-top-right-radius:7px;margin-right:2px}"
				"QTabBar::tab:selected{background:white;font-weight:bold}");
			addToolBar(Qt::TopToolBarArea, fToolBar);
			fToolBar->show();
			fLayout->addWidget(fLocationRow);
			fLayout->addWidget(fTabRow);
			fLocationRow->show();
			fCompactBar->hide();
			menuBar()->show();
			statusBar()->show();
		}
		fLayout->addWidget(fPages, 1);
		fBubble->hide();
	}

	void _SetGlobe(bool on)
	{
		QSettings().setValue("globe", on);
		fMiniEmblem->setVisible(on);
		if (!on) {
			fMiniMovie->stop();
			fMiniMovie->jumpToFrame(0);
		}
	}

	void _SetLoading(bool loading)
	{
		if (loading) {
			fBigMovie->start();
			if (fGlobe->isChecked())
				fMiniMovie->start();
		} else {
			for (QMovie* m : {fMiniMovie, fBigMovie}) {
				m->stop();
				m->jumpToFrame(0);
			}
		}
		fStop->setEnabled(loading);
		fProgress->setRange(0, loading ? 0 : 100);
		fProgress->setValue(loading ? 0 : 100);
		statusBar()->showMessage(loading ? tr("Connecting...") : tr("Document: Done"));
		_UpdateNav();
	}

	void _ShowUrl(const QUrl& url)
	{
		fAddress->setText(url.toString() == kHome ? QString() : url.toString());
		fStatusLock->setEnabled(url.scheme() == "https");
		_UpdateNav();
	}

	void _UpdateNav()
	{
		if (PageView* p = _Current()) {
			fBack->setEnabled(p->CanBack());
			fForward->setEnabled(p->CanForward());
		}
	}

	void _ShowStatus(const QString& text)
	{
		if (!fIsCompact) {
			statusBar()->showMessage(text);
			return;
		}
		if (text.isEmpty()) {
			fBubble->hide();
			return;
		}
		fBubble->setText(text);
		fBubble->adjustSize();
		_PlaceBubble();
		fBubble->show();
		fBubble->raise();
	}

	void _PlaceBubble()
	{
		fBubble->move(4, fPages->height() - fBubble->height() - 4);
	}

	void _Go()
	{
		QString text = fAddress->text().trimmed();
		QUrl url = QUrl::fromUserInput(text);
		if (!text.contains('.') && !text.contains(':')) {
			url = QUrl("https://html.duckduckgo.com/html/");
			QUrlQuery q;
			q.addQueryItem("q", text);
			url.setQuery(q);
		}
		_Current()->Load(url);
	}

	void _TabChanged(int index)
	{
		if (index < 0)
			return;
		PageView* page = (PageView*)fTabs->tabData(index).value<void*>();
		if (page == nullptr)
			return;
		fPages->setCurrentWidget(page);
		_ShowUrl(page->Url());
		setWindowTitle(fTabs->tabText(index) + " - Webscape Netfarer");
	}

	void _CloseTab(int index)
	{
		if (fTabs->count() == 1) {
			close();
			return;
		}
		PageView* page = (PageView*)fTabs->tabData(index).value<void*>();
		fTabs->removeTab(index);
		fPages->removeWidget(page);
		page->deleteLater();
	}

	int _IndexOf(PageView* page) const
	{
		for (int i = 0; i < fTabs->count(); i++) {
			if (fTabs->tabData(i).value<void*>() == page)
				return i;
		}
		return -1;
	}

	PageView* _Current() const
	{
		return qobject_cast<PageView*>(fPages->currentWidget());
	}

	void _About()
	{
		QMessageBox box(this);
		box.setWindowTitle(tr("About Webscape Netfarer"));
		box.setIconPixmap(QPixmap(":/art/emblem_still.png"));
		box.setText(tr("<b>Webscape Netfarer</b> 0.1 preview<br>The Beacon web browser."
			"<br><br>Not affiliated with Netscape. Artwork made with Grok."
			"<br>MIT licence."));
		box.exec();
	}

	QNetworkAccessManager* fNet;
	QVBoxLayout* fLayout;
	QTabBar* fTabs;
	QToolButton* fNewTabButton;
	QWidget* fTabRow;
	QStackedWidget* fPages;
	QLabel* fBubble;
	QProgressBar* fProgress;
	QLabel* fStatusLock;
	QMenu* fMenu;
	QWidget* fCompactBar;
	QWidget* fLocationRow;
	QHBoxLayout* fAddressHost;
	QHBoxLayout* fClassicAddressHost;
	QLineEdit* fAddress;
	QToolBar* fToolBar;
	QLabel* fMiniEmblem;
	QLabel* fBigEmblem;
	QMovie* fMiniMovie;
	QMovie* fBigMovie;
	bool fIsCompact = true;
	QAction *fBack, *fForward, *fReload, *fHome, *fSearch, *fNetfarer, *fPrint,
		*fSecurity, *fStop, *fNewTab, *fCompact, *fGlobe;
};


int
main(int argc, char** argv)
{
	QApplication app(argc, argv);
	app.setOrganizationName("Beacon");
	app.setApplicationName("Webscape Netfarer");
	BrowserWindow window;
	window.show();
	return app.exec();
}

#include "main.moc"
