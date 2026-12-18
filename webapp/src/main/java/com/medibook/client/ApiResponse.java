package com.medibook.client;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import java.lang.reflect.Type;

/** Status code + body of one reply from a service. */
public class ApiResponse {

    private static final Gson GSON = new Gson();

    private final int status;
    private final String body;

    public ApiResponse(int status, String body) {
        this.status = status;
        this.body = body == null ? "" : body;
    }

    public int status() {
        return status;
    }

    public boolean isSuccess() {
        return status >= 200 && status < 300;
    }

    /** The parsed JSON, or null if the body is not valid JSON (e.g. an HTML error page). */
    public JsonElement json() {
        try {
            return JsonParser.parseString(body);
        } catch (JsonParseException e) {
            return null;
        }
    }

    public JsonObject asObject() {
        JsonElement element = json();
        return element != null && element.isJsonObject() ? element.getAsJsonObject() : null;
    }

    /** Converts the body to a Java object, or returns null if it does not match. */
    public <T> T fromJson(Type type) {
        try {
            return GSON.fromJson(body, type);
        } catch (JsonParseException e) {
            return null;
        }
    }

    /** The parsed "error" object from the service's standard error body, or null. */
    private JsonObject errorObject() {
        JsonObject root = asObject();
        if (root != null && root.has("error") && root.get("error").isJsonObject()) {
            return root.getAsJsonObject("error");
        }
        return null;
    }

    /** The service error.code, or null if the reply has no standard error body. */
    public String errorCode() {
        JsonObject error = errorObject();
        if (error != null && error.has("code") && error.get("code").isJsonPrimitive()) {
            return error.get("code").getAsString();
        }
        return null;
    }

    /** The service error.message, or a generic text if the reply has no error body. */
    public String errorMessage() {
        JsonObject error = errorObject();
        if (error != null && error.has("message") && error.get("message").isJsonPrimitive()) {
            return error.get("message").getAsString();
        }
        return "The service answered with an unexpected reply (HTTP " + status + ")";
    }
}
