/**
 * Shared HTTP plumbing for every backend call.
 *
 * The base URL, the error envelope shape, and the "network failure vs. API error"
 * distinction are identical for all endpoints, so they live here once rather than
 * being restated in each service module.
 */

import type { ApiErrorResponse } from "@/types/investigation";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:3301";

export class ApiRequestError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly errorCode: string
  ) {
    super(message);
    this.name = "ApiRequestError";
  }
}

/** Sends a request and returns the parsed JSON body, or throws ApiRequestError. */
export async function requestJson<TResponse>(
  path: string,
  init: RequestInit,
  networkErrorMessage: string
): Promise<TResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, init);
  } catch {
    throw new ApiRequestError(networkErrorMessage, 0, "NetworkError");
  }

  if (!response.ok) {
    const errorBody = await safeParseError(response);
    throw new ApiRequestError(errorBody.detail, response.status, errorBody.error);
  }

  return (await response.json()) as TResponse;
}

/** POSTs a JSON body — the shape every endpoint except /api/investigate uses. */
export async function postJson<TResponse>(
  path: string,
  body: unknown,
  networkErrorMessage: string
): Promise<TResponse> {
  return requestJson<TResponse>(
    path,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
    networkErrorMessage
  );
}

async function safeParseError(response: Response): Promise<ApiErrorResponse> {
  try {
    return (await response.json()) as ApiErrorResponse;
  } catch {
    return {
      error: "UnknownError",
      detail: `Request failed with status ${response.status}.`,
    };
  }
}
