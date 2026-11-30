package com.medibook.servlet;

import com.google.gson.reflect.TypeToken;
import com.medibook.client.ApiClient;
import com.medibook.client.ApiResponse;
import com.medibook.client.ServiceUnavailableException;
import com.medibook.config.AppConfig;
import com.medibook.model.Doctor;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.lang.reflect.Type;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.TreeSet;

/** Lists doctors for index.jsp; calls Doctor GET /api/doctors[?specialty=...]. */
@WebServlet("/doctors")
public class DoctorServlet extends HttpServlet {

    private static final Type DOCTOR_LIST = new TypeToken<List<Doctor>>() { }.getType();
    private static final String BACK = "/doctors";

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        req.setCharacterEncoding("UTF-8");
        String specialty = Errors.trimToNull(req.getParameter("specialty"));

        try {
            String url = AppConfig.DOCTOR_URL + "/api/doctors";

            // All doctors: used to build the specialty dropdown.
            ApiResponse allReply = ApiClient.get(url);
            if (!allReply.isSuccess()) {
                Errors.fromResponse(req, resp, allReply, BACK);
                return;
            }
            List<Doctor> all = allReply.fromJson(DOCTOR_LIST);
            if (all == null) {
                Errors.unexpectedReply(req, resp, BACK);
                return;
            }

            List<Doctor> shown = all;
            if (specialty != null) {
                ApiResponse filteredReply = ApiClient.get(
                        url + "?specialty=" + URLEncoder.encode(specialty, StandardCharsets.UTF_8));
                if (!filteredReply.isSuccess()) {
                    Errors.fromResponse(req, resp, filteredReply, BACK);
                    return;
                }
                shown = filteredReply.fromJson(DOCTOR_LIST);
                if (shown == null) {
                    Errors.unexpectedReply(req, resp, BACK);
                    return;
                }
            }

            TreeSet<String> specialties = new TreeSet<>();
            for (Doctor doctor : all) {
                specialties.add(doctor.getSpecialty());
            }

            req.setAttribute("loaded", Boolean.TRUE);
            req.setAttribute("doctors", shown);
            req.setAttribute("specialties", specialties);
            req.setAttribute("selectedSpecialty", specialty);
            req.getRequestDispatcher("/index.jsp").forward(req, resp);
        } catch (ServiceUnavailableException e) {
            Errors.unavailable(req, resp, BACK);
        }
    }
}
