package com.medibook.servlet;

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

/** Cancels a CONFIRMED appointment via Appointment PUT /api/appointments/{id}/cancel. */
@WebServlet("/cancel")
public class CancelServlet extends HttpServlet {

    private static final String BACK = "/my-appointments";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + BACK);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");

        HttpSession session = req.getSession(false);
        if (session == null || session.getAttribute("patientId") == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp");
            return;
        }

        Integer appointmentId = Errors.parsePositiveInt(req.getParameter("appointmentId"));
        if (appointmentId == null) {
            Errors.show(req, resp, "Invalid appointment ID", BACK);
            return;
        }

        try {
            ApiResponse reply = ApiClient.put(
                    AppConfig.APPOINTMENT_URL + "/api/appointments/" + appointmentId + "/cancel",
                    null);
            if (!reply.isSuccess()) {
                Errors.fromResponse(req, resp, reply, BACK);
                return;
            }
            resp.sendRedirect(req.getContextPath() + BACK + "?cancelled=" + appointmentId);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
