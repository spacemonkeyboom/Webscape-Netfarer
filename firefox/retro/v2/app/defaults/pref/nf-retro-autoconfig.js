// Netfarer retro: enable the tiny autoconfig loader nf-retro.cfg (app dir).
// It only acts in profiles whose prefs say netfarer.retro.enabled=true and that
// have chrome/nf-retro.uc.js. Other profiles (the modern one) are untouched.
pref("general.config.filename", "nf-retro.cfg");
pref("general.config.obscure_value", 0);
pref("general.config.sandbox_enabled", false);
