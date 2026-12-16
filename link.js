/* The one place to set the App Store link. Every button on every page uses it.
   Empty: the home page opens the launch-day sign-up, and other pages go to the home page's last section. */
window.APP_STORE_URL = "";
if (window.APP_STORE_URL) for (const a of document.querySelectorAll("[data-get]")) a.href = window.APP_STORE_URL;
