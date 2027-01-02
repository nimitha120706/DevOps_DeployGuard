package edu.bmsce.deployguard;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertTrue;

class LoginAutomationTest {

    private WebDriver driver;
    private WebDriverWait wait;
    private String baseUrl;
    private String validUser;
    private String validPass;

    private final By loginButton = By.id("loginButton");
    private final By dashboardMain = By.id("dashboardMain");
    private final By loginError = By.id("loginError");

    private void pause(int seconds) {
        try {
            Thread.sleep(seconds * 1000L);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new RuntimeException("Demo interrupted", e);
        }
    }

    @BeforeEach
    void setUp() {
        baseUrl = System.getProperty(
                "test.baseUrl", "http://127.0.0.1:5001"
        ).replaceAll("/$", "");

        validUser = System.getProperty(
                "test.login.user", "civictrack-demo"
        );

        validPass = System.getProperty(
                "test.login.password", "DeployGuard@2025"
        );

        WebDriverManager.chromedriver().setup();

        ChromeOptions options = new ChromeOptions();
        options.addArguments(
                "--no-sandbox",
                "--disable-gpu",
                "--window-size=1280,900"
        );

        driver = new ChromeDriver(options);

        driver.manage().timeouts()
                .implicitlyWait(Duration.ZERO);

        wait = new WebDriverWait(
                driver, Duration.ofSeconds(25)
        );
    }

    @AfterEach
    void tearDown() {
        if (driver != null) {
            try {
                pause(5);
            } finally {
                driver.quit();
            }
        }
    }

    private void openLogin() {
        driver.get(baseUrl + "/login");

        wait.until(
                ExpectedConditions.elementToBeClickable(loginButton)
        );

        pause(3);
    }

    private void submitLogin(String user, String password) {
        WebElement userField = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("username")
                )
        );

        WebElement passField = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("password")
                )
        );

        userField.clear();
        pause(1);

        if (user != null) {
            userField.sendKeys(user);
        }
        pause(2);

        passField.clear();

        if (password != null) {
            passField.sendKeys(password);
        }
        pause(2);

        wait.until(
                ExpectedConditions.elementToBeClickable(loginButton)
        ).click();

        pause(3);
    }

    private void verifyDashboard() {
        wait.until(ExpectedConditions.or(
                ExpectedConditions.visibilityOfElementLocated(dashboardMain),
                ExpectedConditions.visibilityOfElementLocated(loginError)
        ));

        if (!driver.findElements(loginError).isEmpty()
                && driver.findElement(loginError).isDisplayed()) {
            throw new AssertionError(
                    "Login was rejected: "
                            + driver.findElement(loginError).getText()
            );
        }

        assertTrue(
                driver.findElement(dashboardMain).isDisplayed(),
                "Dashboard should be visible after successful login"
        );

        pause(10);
    }

    @Test
    void validCredentials_openDashboard() {
        openLogin();
        submitLogin(validUser, validPass);
        verifyDashboard();

        assertTrue(
                driver.findElement(By.id("dashboardTitle"))
                        .getText().contains("System status")
        );
    }

    @Test
    void invalidPassword_showsError() {
        openLogin();
        submitLogin(validUser, "not-the-password");

        WebElement err = wait.until(
                ExpectedConditions.visibilityOfElementLocated(loginError)
        );

        assertTrue(err.getText().toLowerCase().contains("invalid"));
        pause(5);
    }

    @Test
    void invalidUsername_showsError() {
        openLogin();
        submitLogin("unknown-user", validPass);

        WebElement err = wait.until(
                ExpectedConditions.visibilityOfElementLocated(loginError)
        );

        assertTrue(err.getText().toLowerCase().contains("invalid"));
        pause(5);
    }

    @Test
    void emptyUsername_showsValidation() {
        openLogin();
        submitLogin("", validPass);

        WebElement msg = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("usernameValidation")
                )
        );

        assertTrue(msg.getText().toLowerCase().contains("username"));
        pause(5);
    }

    @Test
    void emptyPassword_showsValidation() {
        openLogin();
        submitLogin(validUser, "");

        WebElement msg = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("passwordValidation")
                )
        );

        assertTrue(msg.getText().toLowerCase().contains("password"));
        pause(5);
    }

    @Test
    void logout_endsSession() {
        openLogin();
        submitLogin(validUser, validPass);
        verifyDashboard();

        WebElement logout = wait.until(
                ExpectedConditions.elementToBeClickable(
                        By.id("logoutButton")
                )
        );

        pause(2);
        logout.click();
        pause(3);

        wait.until(
                ExpectedConditions.visibilityOfElementLocated(loginButton)
        );

        driver.get(baseUrl + "/dashboard");

        wait.until(
                ExpectedConditions.urlContains("/login")
        );

        assertTrue(
                driver.getCurrentUrl().contains("/login"),
                "User should be redirected to login after logout"
        );

        pause(5);
    }
}
