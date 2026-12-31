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

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Faculty demo: Chrome opens login, submits credentials, validates dashboard and errors.
 * Credentials match DEMO_LOGIN_USER / DEMO_LOGIN_PASSWORD (Maven -Dtest.login.*).
 */
class LoginAutomationTest {

    private WebDriver driver;
    private WebDriverWait wait;
    private String baseUrl;
    private String validUser;
    private String validPass;

    @BeforeEach
    void setUp() {
        baseUrl = System.getProperty("test.baseUrl", "http://127.0.0.1:5000").replaceAll("/$", "");
        validUser = System.getProperty("test.login.user", "civictrack-demo");
        validPass = System.getProperty("test.login.password", "DeployGuard@2025");

        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless=new", "--no-sandbox", "--disable-gpu", "--window-size=1280,900");
        driver = new ChromeDriver(options);
        wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(3));
    }

    @AfterEach
    void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    private void openLogin() {
        driver.get(baseUrl + "/login");
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("loginButton")));
    }

    private void submitLogin(String user, String password) {
        WebElement userField = driver.findElement(By.id("username"));
        WebElement passField = driver.findElement(By.id("password"));
        userField.clear();
        passField.clear();
        if (user != null) {
            userField.sendKeys(user);
        }
        if (password != null) {
            passField.sendKeys(password);
        }
        driver.findElement(By.id("loginButton")).click();
    }

    @Test
    void validCredentials_openDashboard() {
        openLogin();
        submitLogin(validUser, validPass);
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("dashboardMain")));
        assertTrue(driver.findElement(By.id("dashboardTitle")).getText().contains("System status"));
    }

    @Test
    void invalidPassword_showsError() {
        openLogin();
        submitLogin(validUser, "not-the-password");
        WebElement err = wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("loginError")));
        assertTrue(err.getText().toLowerCase().contains("invalid"));
    }

    @Test
    void invalidUsername_showsError() {
        openLogin();
        submitLogin("unknown-user", validPass);
        WebElement err = wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("loginError")));
        assertTrue(err.getText().toLowerCase().contains("invalid"));
    }

    @Test
    void emptyUsername_showsValidation() {
        openLogin();
        submitLogin("", validPass);
        WebElement msg = wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("usernameValidation")));
        assertTrue(msg.getText().toLowerCase().contains("username"));
    }

    @Test
    void emptyPassword_showsValidation() {
        openLogin();
        submitLogin(validUser, "");
        WebElement msg = wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("passwordValidation")));
        assertTrue(msg.getText().toLowerCase().contains("password"));
    }

    @Test
    void logout_endsSession() {
        openLogin();
        submitLogin(validUser, validPass);
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("logoutButton")));
        driver.findElement(By.id("logoutButton")).click();
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("loginButton")));
        driver.get(baseUrl + "/dashboard");
        wait.until(ExpectedConditions.urlContains("/login"));
        assertEquals(true, driver.getCurrentUrl().contains("/login"));
    }
}