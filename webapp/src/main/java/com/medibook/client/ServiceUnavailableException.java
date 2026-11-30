package com.medibook.client;

/** Thrown when a Flask service cannot be reached (connection refused, timeout...). */
public class ServiceUnavailableException extends Exception {

    public static final String USER_MESSAGE = "This service is temporarily unavailable, please try again";

    public ServiceUnavailableException(Throwable cause) {
        super(USER_MESSAGE, cause);
    }
}
