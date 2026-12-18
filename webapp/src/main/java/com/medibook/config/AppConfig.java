package com.medibook.config;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Properties;

/** Reads config.properties once. The only place that knows URLs and the team number. */
public final class AppConfig {

    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = AppConfig.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in == null) {
                throw new IllegalStateException("config.properties not found on the classpath");
            }
            PROPS.load(new InputStreamReader(in, StandardCharsets.UTF_8));
        } catch (IOException e) {
            throw new IllegalStateException("Could not read config.properties", e);
        }
    }

    public static final int TEAM_NUMBER = Integer.parseInt(PROPS.getProperty("team.number", "0").trim());
    public static final String CLINIC_NAME = "MediBook-" + TEAM_NUMBER;
    public static final int BOOKING_FEE = 20 + TEAM_NUMBER;
    public static final int LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3);

    public static final String APPOINTMENT_URL = url("appointment.url", "APPOINTMENT_SERVICE_URL");
    public static final String DOCTOR_URL = url("doctor.url", "DOCTOR_SERVICE_URL");
    public static final String BILLING_URL = url("billing.url", "BILLING_SERVICE_URL");
    public static final String PATIENT_URL = url("patient.url", "PATIENT_SERVICE_URL");
    public static final String NOTIFICATION_URL = url("notification.url", "NOTIFICATION_SERVICE_URL");

    public static final int CONNECT_TIMEOUT_SECONDS = Integer.parseInt(PROPS.getProperty("http.connect.timeout", "3").trim());
    public static final int REQUEST_TIMEOUT_SECONDS = Integer.parseInt(PROPS.getProperty("http.request.timeout", "5").trim());

    private AppConfig() {
    }

    private static String url(String key, String envVar) {
        String envValue = System.getenv(envVar);
        String value = (envValue != null && !envValue.isBlank()) ? envValue : PROPS.getProperty(key);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException("Missing " + key + " in config.properties");
        }
        value = value.trim();
        return value.endsWith("/") ? value.substring(0, value.length() - 1) : value;
    }
}
