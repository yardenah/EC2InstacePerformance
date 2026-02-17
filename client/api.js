export const API_URL = "http://127.0.0.1:8000/api";

// Show Instance Performance 
export async function instancePerformance(ip_address, time_period, intervals) {
  const res = await fetch(`${API_URL}/instance_performance`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ip_address, time_period, intervals}),
  });

  const data = await res.json();

  if (!res.ok) {
    const errorMessage = typeof data === 'string' ? data : (data.message || "Fetch failed");
    throw new Error(errorMessage);
  }

  return data; 
}