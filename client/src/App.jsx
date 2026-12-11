import { useEffect, useState } from "react";

export default function App() {
  const [message, setMessage] = useState("Connecting to backend...");

  useEffect(() => {
    fetch("/api/hello")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend request failed");
        }
        return response.json();
      })
      .then((data) => setMessage(data.message))
      .catch((error) => {
        setMessage("Error: " + error.message);
      });
  }, []);

  return (
    <div>
      <h1>{message}</h1>
    </div>
  );
}