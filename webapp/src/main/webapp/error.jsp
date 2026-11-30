<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Something went wrong"/>
<%@ include file="/WEB-INF/jspf/header.jspf" %>

<section class="auth">
  <h1>Something went wrong</h1>
  <p class="notice error">
    <c:choose>
      <c:when test="${not empty errorMessage}"><c:out value="${errorMessage}"/></c:when>
      <c:otherwise>An unexpected problem occurred. Please try again.</c:otherwise>
    </c:choose>
  </p>
  <c:set var="target" value="${empty backUrl ? '/doctors' : backUrl}"/>
  <a class="btn" href="${ctx}${target}">Go back</a>
</section>

<%@ include file="/WEB-INF/jspf/footer.jspf" %>
