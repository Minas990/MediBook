<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%-- This page needs data from SlotServlet. If it was opened directly, go back to the doctor list. --%>
<c:if test="${empty doctor}">
  <c:redirect url="/doctors"/>
</c:if>
<c:set var="pageTitle" value="Slots"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<p class="crumb"><a href="${ctx}/doctors">&larr; All doctors</a></p>

<h1><c:out value="${doctor.name}"/></h1>
<p class="muted">
  <c:out value="${doctor.specialty}"/> &middot; Room <c:out value="${doctor.room}"/> &middot;
  <fmt:formatNumber value="${doctor.consultationFee}" pattern="#,##0.00"/> EGP consultation
</p>

<form method="get" action="${ctx}/slots" class="filter">
  <input type="hidden" name="doctorId" value="${doctor.doctorId}">
  <label for="date">Date</label>
  <input type="date" id="date" name="date" value="<c:out value='${selectedDate}'/>">
  <button type="submit" class="btn small">Filter</button>
  <c:if test="${not empty selectedDate}">
    <a href="${ctx}/slots?doctorId=${doctor.doctorId}" class="clear">Show all dates</a>
  </c:if>
</form>

<c:choose>
  <c:when test="${empty slotsByDate}">
    <p class="empty">
      <c:choose>
        <c:when test="${not empty selectedDate}">No free slots on this date. Try another date or show all dates.</c:when>
        <c:otherwise>This doctor has no free slots right now. Please check again later.</c:otherwise>
      </c:choose>
    </p>
  </c:when>
  <c:otherwise>
    <c:forEach var="entry" items="${slotsByDate}">
      <section class="day">
        <h2><c:out value="${entry.key}"/></h2>
        <ul class="slot-row">
          <c:forEach var="slot" items="${entry.value}">
            <li>
              <%-- Phase 2: QuoteServlet (mapped to /quote) will show book.jsp --%>
              <a class="slot" href="${ctx}/quote?doctorId=${doctor.doctorId}&amp;slotId=${slot.slotId}">
                <c:out value="${slot.startTime}"/>
              </a>
            </li>
          </c:forEach>
        </ul>
      </section>
    </c:forEach>
  </c:otherwise>
</c:choose>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
