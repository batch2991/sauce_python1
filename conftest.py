import pytest,allure,shutil,subprocess,base64,time
from playwright.sync_api import Page,Playwright
from pathlib import Path
from slugify import slugify
from filelock import FileLock

from pages.CartPage import CartPage
from pages.LoginPage import LoginPage
from pages.ProductPage import ProductPage


@pytest.fixture(autouse=True)
def set_playwright_timeouts(page: Page):
    page.set_default_timeout(30000)
    page.set_default_navigation_timeout(60000)

@pytest.fixture(scope="session")
def auth_state_file(playwright:Playwright, tmp_path_factory) -> str:
    # Get the shared root temp directory across all xdist workers
    auth_dir = Path("reports/.auth").resolve()
    auth_dir.mkdir(parents=True, exist_ok=True)
    auth_file = auth_dir / "auth.json"
    lock_file = auth_dir / "auth.json.lock"

    with FileLock(str(lock_file)):
        is_stale = auth_file.exists() and (time.time() - auth_file.stat().st_mtime > 300)
        if not auth_file.exists() or is_stale:
            browser=playwright.chromium.launch()
            context = browser.new_context()
            page = context.new_page()
            page.goto("https://www.saucedemo.com")
            page.get_by_placeholder("Username").fill("standard_user")
            page.get_by_placeholder("Password").fill("secret_sauce")
            page.get_by_role("button",name='Login').click()
            page.wait_for_url("**/inventory.html")             
            context.storage_state(path=str(auth_file))
            context.close()
            browser.close()

    return str(auth_file)

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args,auth_state_file):
    video_dir = Path("reports/videos").resolve()
    video_dir.mkdir(parents=True, exist_ok=True)

    return {
        **browser_context_args,
        "record_video_dir": str(video_dir),
        "storage_state": auth_state_file,
    }

@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # CALL PHASE: Capture screenshot and video path for ALL tests
    if report.when == "call":

        if "page" in item.funcargs:
            page = item.funcargs["page"]

            if page.video:
                item._video_src = page.video.path()

            # Screenshot for PASS, FAIL and RERUN
            screenshot_dir = Path("reports/screenshots").resolve()
            screenshot_dir.mkdir(parents=True, exist_ok=True)

            screen_file = screenshot_dir / f"{slugify(item.nodeid)}.png"

            page.screenshot(path=str(screen_file), full_page=True)

            allure.attach.file(
                str(screen_file),
                name=f"Screenshot - {slugify(item.nodeid)}",
                attachment_type=allure.attachment_type.PNG,
            )

        # Save video for ALL outcomes
        item._should_save_video = True

    # TEARDOWN PHASE: Attach video for ALL tests
    if report.when == "teardown":

        video_src = getattr(item, "_video_src", None)

        if video_src:
            video_path = Path(video_src)

            if getattr(item, "_should_save_video", False) and video_path.exists():

                allure.attach.file(
                    str(video_path),
                    name=f"Video - {slugify(item.nodeid)}",
                    attachment_type=allure.attachment_type.WEBM,
                )

@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session):
    # Only run on the main controller process (safe for pytest-xdist too)
    if not hasattr(session.config, "workerinput"):
        root_dir = Path(session.config.rootdir)
        results_dir = root_dir / "reports" / "allure-results"
        report_dir = root_dir / "reports" / "allure-report"

        results_dir.mkdir(parents=True, exist_ok=True)

        # 1. Write environment.properties BEFORE generating the report
        env_file = results_dir / "environment.properties"
        env_file.write_text(
            "Project=SauceDemo Automation\n"
            "Framework=Playwright Python + Pytest\n"
            "Browser=Chromium\n"
            "URL=https://saucedemo.com",
            encoding="utf-8",
        )

        # 2. Generate the standalone single-file HTML report
        allure_cmd = shutil.which("allure")
        if allure_cmd:
            subprocess.run(
                [
                    allure_cmd,
                    "generate",
                    str(results_dir),
                    "-o",
                    str(report_dir),
                    "--clean",
                    "--single-file",
                ],
                check=False,
            )

            generated_html = report_dir / "index.html"
            final_html = report_dir / "SauceDemo_Test_Report.html"

            if generated_html.exists():
                html_content = generated_html.read_text(encoding="utf-8")

                # 3. Encode custom logo as Base64 (works offline in email attachments)
                custom_logo = root_dir / "assets" / "logo.png"
                logo_b64 = ""
                if custom_logo.exists():
                    logo_b64 = base64.b64encode(
                        custom_logo.read_bytes()
                    ).decode("utf-8")

                logo_style = ""
                if logo_b64:
                    logo_style = f"""
                    .side-nav__brand {{
                        background: url('data:image/png;base64,{logo_b64}') no-repeat left center !important;
                        background-size: 32px 32px !important;
                        padding-left: 42px !important;
                    }}
                    """

                # 4. Inject Custom Logo + Custom Sidebar Title + Custom Report Heading
                custom_inject = f"""
                <style>
                    {logo_style}
                    /* Replace "Allure" text next to logo */
                    .side-nav__brand-text {{
                        font-size: 0 !important;
                    }}
                    .side-nav__brand-text::after {{
                        content: "SauceDemo";
                        font-size: 16px !important;
                    }}
                </style>
                 <script>
                    document.title = "SauceDemo E2E Test Report";
                    const observer = new MutationObserver(() => {{
                        document.querySelectorAll('.widget__title').forEach((el) => {{
                            if (/allure report/i.test(el.textContent)) {{
                                el.textContent = el.textContent.replace(/allure report/i, 'SAUCE DEMO');
                            }}
                        }});
                    }});
                    observer.observe(document.documentElement, {{ childList: true, subtree: true }});
                </script>
                </head>
                """

                html_content = html_content.replace("</head>", custom_inject, 1)

                # 5. Save as final standalone HTML file and remove index.html
                final_html.write_text(html_content, encoding="utf-8")
                generated_html.unlink(missing_ok=True)
        else:
            print(
                "\n[Warning] 'allure' CLI not found in PATH. Skipping HTML report generation."
            )




@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)

@pytest.fixture
def authenticated_product_page(page:Page)->ProductPage:
    product=ProductPage(page)
    return product

@pytest.fixture
def product_page(page: Page) -> ProductPage:
    product = ProductPage(page)
    product.open_url("https://www.saucedemo.com/inventory.html")
    assert product.get_heading(), "Failed to load Products page"
    return product

@pytest.fixture
def cart_page(page: Page) -> CartPage:
    return CartPage(page)