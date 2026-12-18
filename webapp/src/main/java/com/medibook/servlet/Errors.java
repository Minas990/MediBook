package com.medibook.servlet;

import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

/** One way to show every failure: forward to error.jsp with a friendly message. */
final class Errors {

    private static final int MIN_ERROR_STATUS = 400;
    private static final int MAX_ERROR_STATUS = 599;

    private Errors() {
    }

    /** backUrl is relative to the application, e.g. "/register.jsp". */
    static void show(HttpServletRequest req, HttpServletResponse resp, String message, String backUrl)
            throws ServletException, IOException {
        show(req, resp, HttpServletResponse.SC_BAD_REQUEST, null, message, backUrl);
    }

    /** Shows error.jsp with the service's error.message (and optional error.code). */
    static void show(HttpServletRequest req, HttpServletResponse resp, int status, String errorCode,
            String message, String backUrl) throws ServletException, IOException {
        req.setAttribute("errorStatus", status);
        req.setAttribute("errorCode", errorCode);
        req.setAttribute("errorMessage", message);
        req.setAttribute("backUrl", backUrl);
        if (!resp.isCommitted()) {
            resp.setStatus(status);
        }
        req.getRequestDispatcher("/error.jsp").forward(req, resp);
    }

    static void fromResponse(HttpServletRequest req, HttpServletResponse resp, ApiResponse reply, String backUrl)
            throws ServletException, IOException {
        int status = reply.status();
        if (status < MIN_ERROR_STATUS || status > MAX_ERROR_STATUS) {
            status = HttpServletResponse.SC_BAD_GATEWAY;
        }
        show(req, resp, status, reply.errorCode(), reply.errorMessage(), backUrl);
    }

    static void unavailable(HttpServletRequest req, HttpServletResponse resp, String backUrl)
            throws ServletException, IOException {
        show(req, resp, HttpServletResponse.SC_SERVICE_UNAVAILABLE, "SERVICE_UNAVAILABLE",
                ServiceUnavailableException.USER_MESSAGE, backUrl);
    }

    static void unexpectedReply(HttpServletRequest req, HttpServletResponse resp, String backUrl)
            throws ServletException, IOException {
        show(req, resp, HttpServletResponse.SC_BAD_GATEWAY, "INVALID_SERVICE_RESPONSE",
                "The service answered with data this page cannot read", backUrl);
    }

    static String trimToNull(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }

    static Integer parsePositiveInt(String value) {
        String trimmed = trimToNull(value);
        if (trimmed == null) {
            return null;
        }
        try {
            int parsed = Integer.parseInt(trimmed);
            return parsed > 0 ? parsed : null;
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
