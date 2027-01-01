package edu.bmsce.deployguard;

import io.github.bonigarcia.wdm.WebDriverManager;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;

import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertTrue;

class CivicTrackUiTest {

    private WebDriver driver;
    private String baseUrl;

    @BeforeEach
    void setUp() {
        baseUrl = System.getProperty("test.baseUrl", "http://127.0.0.1:5000");
        WebDriverManager.chromedriver().setup();
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless=new", "--no-sandbox", "--disable-gpu", "--window-size=1280,800");
        driver = new ChromeDriver(options);
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(5));
    }

    @AfterEach
    void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    @Test
    void homePageShowsCivicTrackAndComplaintForm() {
        driver.get(baseUrl + "/civictrack");
        String body = driver.findElement(By.tagName("body")).getText();
        assertTrue(body.contains("CivicTrack") || body.contains("complaint"),
                "Home page should load CivicTrack UI");
    }

    @Test
    void dashboardPollsHealthEndpoint() {
        driver.get(baseUrl + "/dashboard");
        String body = driver.findElement(By.tagName("body")).getText();
        assertTrue(body.contains("health") || body.contains("Health") || body.contains("status"),
                "Dashboard should reference health/status");
    }
}