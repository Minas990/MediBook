package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** login.jsp posts here; calls Patient POST /api/patients/login and stores patient_id in the session. */
@WebServlet("/login")
public class LoginServlet extends HttpServlet {

    private static final String BACK = "/login.jsp";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + BACK);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        JsonObject body = new JsonObject();
        body.addProperty("email", req.getParameter("email") == null ? "" : req.getParameter("email"));
        body.addProperty("password", req.getParameter("password") == null ? "" : req.getParameter("password"));

        try {
            ApiResponse reply = ApiClient.post(AppConfig.PATIENT_URL + "/api/patients/login", body);
            if (!reply.isSuccess()) {
                Errors.fromResponse(req, resp, reply, BACK);
                return;
            }

            JsonObject patient = reply.asObject();
            if (patient == null || !patient.has("patient_id") || !patient.has("name")) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            // New session id after login (prevents session fixation).
            HttpSession old = req.getSession(false);
            if (old != null) {
                old.invalidate();
            }
            HttpSession session = req.getSession(true);
            session.setAttribute("patientId", patient.get("patient_id").getAsInt());
            session.setAttribute("patientName", patient.get("name").getAsString());

            resp.sendRedirect(req.getContextPath() + "/doctors");
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
