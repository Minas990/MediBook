<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Doctor dashboard"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="dashboard-heading">
  <div>
    <p class="eyebrow">CLINIC WORKSPACE</p>
    <h1>Doctor dashboard</h1>
    <p class="muted">A quick overview of your clinic schedule and appointments.</p>
  </div>
  <span class="preview-badge">Preview</span>
</section>

<div class="notice warn" role="status">
  This dashboard is currently a UI preview. Doctor sign-in and appointment-management APIs are not configured yet,
  so patient details and appointment actions are intentionally not shown.
</div>

<section class="dashboard-stats" aria-label="Appointment summary">
  <article class="stat-card">
    <span class="stat-label">Today's appointments</span>
    <strong class="stat-value">—</strong>
    <span class="stat-caption">Waiting for doctor appointment data</span>
  </article>
  <article class="stat-card">
    <span class="stat-label">Upcoming</span>
    <strong class="stat-value">—</strong>
    <span class="stat-caption">Your next scheduled visits</span>
  </article>
  <article class="stat-card">
    <span class="stat-label">Completed visits</span>
    <strong class="stat-value">—</strong>
    <span class="stat-caption">Completed appointment total</span>
  </article>
</section>

<section class="card dashboard-appointments">
  <div class="dashboard-section-heading">
    <div>
      <h2>Appointment schedule</h2>
      <p class="muted">Patient and appointment information will appear here when the doctor APIs are connected.</p>
    </div>
    <span class="schedule-date">Schedule</span>
  </div>

  <div class="table-scroll">
    <table class="appointment-table">
      <thead>
        <tr>
          <th scope="col">Time</th>
          <th scope="col">Patient</th>
          <th scope="col">Reason</th>
          <th scope="col">Status</th>
          <th scope="col">Action</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td colspan="5" class="table-empty">
            <strong>No appointment data available</strong>
            <span>Once doctor access is added, your schedule and completion actions will show here.</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<div class="actions dashboard-actions">
  <a class="btn" href="${ctx}/doctors">Browse doctors</a>
</div>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
