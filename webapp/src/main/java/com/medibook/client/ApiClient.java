package com.medibook.client;

import com.google.gson.Gson;
import com.medibook.config.AppConfig;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

/** The only class that talks HTTP to the Flask services. */
public final class ApiClient {

    private static final Gson GSON = new Gson();

    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(AppConfig.CONNECT_TIMEOUT_SECONDS))
            .build();

    private ApiClient() {
    }

    public static ApiResponse get(String url) throws ServiceUnavailableException {
        HttpRequest request = base(url).GET().build();
        return send(request);
    }

    public static ApiResponse post(String url, Object body) throws ServiceUnavailableException {
        HttpRequest request = base(url)
                .header("Content-Type", "application/json; charset=UTF-8")
                .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(body), StandardCharsets.UTF_8))
                .build();
        return send(request);
    }

    public static ApiResponse put(String url, Object body) throws ServiceUnavailableException {
        HttpRequest request = base(url)
                .header("Content-Type", "application/json; charset=UTF-8")
                .PUT(HttpRequest.BodyPublishers.ofString(body == null ? "{}" : GSON.toJson(body), StandardCharsets.UTF_8))
                .build();
        return send(request);
    }

    private static HttpRequest.Builder base(String url) {
        return HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(AppConfig.REQUEST_TIMEOUT_SECONDS))
                .header("Accept", "application/json");
    }

    private static ApiResponse send(HttpRequest request) throws ServiceUnavailableException {
        try {
            HttpResponse<String> response = CLIENT.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            return new ApiResponse(response.statusCode(), response.body());
        } catch (IOException e) {
            // connection refused, timeout, connection reset...
            throw new ServiceUnavailableException(e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new ServiceUnavailableException(e);
        }
    }
}
