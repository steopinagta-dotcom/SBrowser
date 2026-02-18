import sys
import os

# --- ADDED: FIXES FOR STARTUP HANGS ---
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--no-sandbox --disable-gpu" 

from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *

class AdBlocker(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        ad_domains = ["doubleclick.net", "googleadservices.com", "adnxs.com"]
        url = info.requestUrl().toString()
        for domain in ad_domains:
            if domain in url:
                info.block(True)

class SBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        # ADDED: This ensures the browser doesn't look tiny on high-res screens
        QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
        
        self.setWindowTitle("SBrowser Ultra")
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_current_tab)
        self.setCentralWidget(self.tabs)

        # UI Styling
        self.setStyleSheet("QMainWindow { background-color: #121212; } QToolBar { background-color: #1e1e1e; color: white; border: none; } QLineEdit { background-color: #2d2d2d; color: white; border-radius: 10px; padding: 5px; }")

        # Toolbar
        nav_bar = QToolBar()
        self.addToolBar(nav_bar)

        back_btn = QAction("←", self)
        back_btn.triggered.connect(lambda: self.tabs.currentWidget().back())
        nav_bar.addAction(back_btn)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        nav_bar.addWidget(self.url_bar)

        # AdBlocker
        self.interceptor = AdBlocker()
        QWebEngineProfile.defaultProfile().setUrlRequestInterceptor(self.interceptor)

        self.add_new_tab(QUrl("https://www.google.com"), "Homepage")
        self.showMaximized()

    def add_new_tab(self, qurl, label):
        browser = QWebEngineView()
        browser.setUrl(qurl)
        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)
        browser.urlChanged.connect(lambda q: self.url_bar.setText(q.toString()))

    def navigate_to_url(self):
        u = self.url_bar.text()
        if not u.startswith("http"): u = "https://" + u
        self.tabs.currentWidget().setUrl(QUrl(u))

    def close_current_tab(self, i):
        if self.tabs.count() > 1: self.tabs.removeTab(i)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SBrowser()
    sys.exit(app.exec_())
