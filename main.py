import sys
import os
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

# --- AD BLOCKER ENGINE ---
class AdBlocker(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        ad_domains = [
            "doubleclick.net", "googleadservices.com", "adnxs.com", 
            "adsystem.com", "adservice.google.com", "quantserve.com",
            "scorecardresearch.com", "zedo.com", "amazon-adsystem.com"
        ]
        url = info.requestUrl().toString()
        for domain in ad_domains:
            if domain in url:
                info.block(True)

# --- MAIN BROWSER WINDOW ---
class SBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SBrowser - Ultra")
        self.setWindowIcon(self.style().standardIcon(QStyle.SP_ComputerIcon))
        
        # Initialize Tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.tabBarDoubleClicked.connect(self.tab_open_doubleclick)
        self.tabs.currentChanged.connect(self.current_tab_changed)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_current_tab)
        self.setCentralWidget(self.tabs)

        # Ad Blocker Setup
        self.interceptor = AdBlocker()
        QWebEngineProfile.defaultProfile().setUrlRequestInterceptor(self.interceptor)

        # Styling (Cyber Dark Theme)
        self.setStyleSheet("""
            QMainWindow { background-color: #121212; }
            QToolBar { background-color: #1e1e1e; border: none; padding: 5px; spacing: 10px; }
            QLineEdit { background-color: #2d2d2d; color: white; border-radius: 15px; padding: 5px 15px; border: 1px solid #3d3d3d; font-size: 14px; }
            QPushButton { color: white; border: none; padding: 5px; font-weight: bold; }
            QPushButton:hover { background-color: #3d3d3d; border-radius: 5px; }
            QTabBar::tab { background: #2d2d2d; color: #b1b1b1; padding: 10px; border-top-left-radius: 10px; border-top-right-radius: 10px; min-width: 120px; }
            QTabBar::tab:selected { background: #121212; color: #00ffcc; border-bottom: 2px solid #00ffcc; }
        """)

        # Navigation Bar
        nav_bar = QToolBar("Navigation")
        self.addToolBar(nav_bar)

        back_btn = QPushButton("←")
        back_btn.clicked.connect(lambda: self.tabs.currentWidget().back())
        nav_bar.addWidget(back_btn)

        next_btn = QPushButton("→")
        next_btn.clicked.connect(lambda: self.tabs.currentWidget().forward())
        nav_bar.addWidget(next_btn)

        reload_btn = QPushButton("↻")
        reload_btn.clicked.connect(lambda: self.tabs.currentWidget().reload())
        nav_bar.addWidget(reload_btn)

        home_btn = QPushButton("🏠")
        home_btn.clicked.connect(self.navigate_home)
        nav_bar.addWidget(home_btn)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        nav_bar.addWidget(self.url_bar)

        # Cool Features Buttons
        new_tab_btn = QPushButton("➕")
        new_tab_btn.clicked.connect(lambda: self.add_new_tab(QUrl("https://www.google.com"), "New Tab"))
        nav_bar.addWidget(new_tab_btn)

        dark_btn = QPushButton("🌙 Dark")
        dark_btn.clicked.connect(self.force_dark_mode)
        nav_bar.addWidget(dark_btn)

        pdf_btn = QPushButton("📄 PDF")
        pdf_btn.clicked.connect(self.save_as_pdf)
        nav_bar.addWidget(pdf_btn)

        shield_btn = QPushButton("🛡️ Clean")
        shield_btn.clicked.connect(self.clear_cache)
        nav_bar.addWidget(shield_btn)

        # Startup
        self.add_new_tab(QUrl("https://www.google.com"), "Homepage")
        self.showMaximized()

    # --- FUNCTIONALITY ---
    def add_new_tab(self, qurl=None, label="Blank"):
        if qurl is None: qurl = QUrl("https://www.google.com")
        browser = QWebEngineView()
        browser.setUrl(qurl)
        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)

        # Update bar when URL changes
        browser.urlChanged.connect(lambda qurl, browser=browser: self.update_url(qurl, browser))
        browser.loadFinished.connect(lambda _, i=i, browser=browser: self.tabs.setTabText(i, browser.page().title()[:15]))

    def tab_open_doubleclick(self, i):
        if i == -1: self.add_new_tab()

    def current_tab_changed(self, i):
        qurl = self.tabs.currentWidget().url()
        self.update_url(qurl, self.tabs.currentWidget())

    def close_current_tab(self, i):
        if self.tabs.count() < 2: return
        self.tabs.removeTab(i)

    def update_url(self, q, browser=None):
        if browser != self.tabs.currentWidget(): return
        self.url_bar.setText(q.toString())

    def navigate_home(self):
        self.tabs.currentWidget().setUrl(QUrl("https://www.google.com"))

    def navigate_to_url(self):
        q = QUrl(self.url_bar.text())
        if q.scheme() == "": q.setScheme("http")
        self.tabs.currentWidget().setUrl(q)

    def force_dark_mode(self):
        script = """
        (function() {
            var style = document.createElement('style');
            style.innerHTML = 'html, body { background-color: #121212 !important; color: #e0e0e0 !important; } * { border-color: #444 !important; }';
            document.head.appendChild(style);
        })();
        """
        self.tabs.currentWidget().page().runJavaScript(script)

    def clear_cache(self):
        QWebEngineProfile.defaultProfile().cookieStore().deleteAllCookies()
        QWebEngineProfile.defaultProfile().clearHttpCache()
        QMessageBox.information(self, "S-Shield", "All cookies and cache cleared successfully!")

    def save_as_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", "", "PDF files (*.pdf)")
        if path:
            self.tabs.currentWidget().page().printToPdf(path)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("SBrowser")
    window = SBrowser()
    sys.exit(app.exec_())
