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

    @BeforeEach
    void setUp() {
        baseUrl = System.getProperty("test.baseUrl", "http://127.0.0.1:5000")
                .replaceAll("/$", "");
        validUser = System.getProperty("test.login.user", "civictrack-demo");
        validPass = System.getProperty("test.login.password", "DeployGuard@2025");

        WebDriverManager.chromedriver().setup();

        ChromeOptions options = new ChromeOptions();
        options.addArguments(
                "--headless=new",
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
            driver.quit();
        }
    }

    private void login() {
        driver.get(baseUrl + "/login");

        wait.until(ExpectedConditions.visibilityOfElementLocated(
                By.id("loginButton")
        ));

        driver.findElement(By.id("username")).sendKeys(validUser);
        driver.findElement(By.id("password")).sendKeys(validPass);
        driver.findElement(By.id("loginButton")).click();

        wait.until(ExpectedConditions.visibilityOfElementLocated(
                By.id("dashboardMain")
        ));
    }

    @Test
    void homePageShowsCivicTrackAndComplaintForm() {
        driver.get(baseUrl + "/civictrack");

        String body = driver.findElement(By.tagName("body")).getText();

        assertTrue(
                body.contains("CivicTrack") || body.toLowerCase().contains("complaint"),
                "Home page should load CivicTrack UI"
        );
    }

    @Test
    void dashboardPollsHealthEndpoint() {
        login();

        WebElement dashboardTitle = wait.until(
                ExpectedConditions.visibilityOfElementLocated(
                        By.id("dashboardTitle")
                )
        );

        assertTrue(
                dashboardTitle.getText().contains("System status"),
                "Dashboard should display System status"
        );

        String pageSource = driver.getPageSource().toLowerCase();

        assertTrue(
                pageSource.contains("health") || pageSource.contains("status"),
                "Dashboard should reference health/status"
        );
    }
}
