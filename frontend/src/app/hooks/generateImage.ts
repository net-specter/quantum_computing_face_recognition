import { API_BASE_URL } from "../services/api";

export async function fetchGetData (url: string): Promise<string> {
  const response = await fetch(`${API_BASE_URL}/${url}`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
    },
  });
  const data = await response.json();
  return data;
}

export async function fetchPostData (url: string, body: any): Promise<string> {
  const response = await fetch(`${API_BASE_URL}/${url}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return data;
}

// add FormData POST helper (no Content-Type header so browser sets multipart boundary)
export async function postFormData(
  url: string,
  data: FormData,
): Promise<any> {
  const response = await fetch(`${API_BASE_URL}/${url}`, {
    method: "POST",
    body: data,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  return response.json();
}
