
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

class CivicTrackUiTest {

    private WebDriver driver;
    private WebDriverWait wait;
    private String baseUrl;
    private String validUser;
    private String validPass;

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
        baseUrl = System.getProperty("test.baseUrl", "http://127.0.0.1:5001")
                .replaceAll("/$", "");
        validUser = System.getProperty("test.login.user", "civictrack-demo");
        validPass = System.getProperty("test.login.password", "DeployGuard@2025");

        WebDriverManager.chromedriver().setup();

        ChromeOptions options = new ChromeOptions();
        options.addArguments(
                "--no-sandbox",
                "--disable-gpu",
                "--window-size=1280,900"
        );

        driver = new ChromeDriver(options);
        wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(3));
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

    private void login() {
        driver.get(baseUrl + "/login");
        pause(3);

        wait.until(ExpectedConditions.visibilityOfElementLocated(
                By.id("loginButton")
        ));

        driver.findElement(By.id("username")).sendKeys(validUser);
        pause(2);

        driver.findElement(By.id("password")).sendKeys(validPass);
        pause(2);

        driver.findElement(By.id("loginButton")).click();
        pause(3);

        wait.until(ExpectedConditions.visibilityOfElementLocated(
                By.id("dashboardMain")
        ));

        pause(5);
    }

    @Test
    void homePageShowsCivicTrackAndComplaintForm() {
        driver.get(baseUrl + "/");
        pause(5);

        String body = driver.findElement(By.tagName("body")).getText();

        assertTrue(
                body.contains("CivicTrack") || body.toLowerCase().contains("complaint"),
                "Home page should load CivicTrack UI"
        );

        pause(8);
    }

    @Test
    void dashboardPollsHealthEndpoint() {
        login();

        WebElement dashboardTitle = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("dashboardTitle")
                )
        );

        pause(5);

        assertTrue(
                dashboardTitle.getText().contains("System status"),
                "Dashboard should display System status"
        );

        pause(5);

        String pageSource = driver.getPageSource().toLowerCase();

        assertTrue(
                pageSource.contains("health") || pageSource.contains("status"),
                "Dashboard should reference health/status"
        );

        pause(10);
    }
}
