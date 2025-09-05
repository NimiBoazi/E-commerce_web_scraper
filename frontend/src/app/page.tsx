// src/app/page.tsx
"use client";

import { useState, FormEvent } from "react";

interface ScrapedItem {
  title: string;
  price?: string | null;
  url?: string | null;
  source: string;
  image_url?: string | null; // This field is already present, which is good!
  average_rating?: string | null;
  error?: string | null;
}

// Define the scraping methods available
const SCRAPING_METHODS = [
  { value: "basic", label: "Basic Scraping" },
  { value: "llm", label: "LLM Scraping" },
  { value: "firecrawl", label: "Firecrawl" },
];

const API_BASE_URL = "http://localhost:8000"; // Your FastAPI backend URL

export default function HomePage() {
  const [productName, setProductName] = useState<string>("");
  const [scrapingMethod, setScrapingMethod] = useState<string>(SCRAPING_METHODS[0].value);
  const [results, setResults] = useState<ScrapedItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setIsLoading(true);
    setError(null);
    setResults([]);

    if (!productName.trim()) {
      setError("Product name cannot be empty.");
      setIsLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/scrape`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product_name: productName, method: scrapingMethod }),
      });

      if (!response.ok) {
        let errorMessage = `Error: ${response.status} ${response.statusText}`;
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorMessage;
        } catch (e) { /* Ignore */ }
        throw new Error(errorMessage);
      }

      const data: ScrapedItem[] = await response.json();
      console.log("Received data from API (in handleSubmit):", JSON.stringify(data, null, 2)); // Stringify to see full structure
      data.forEach(item => {
        console.log(`Item in forEach: "${item.title}", Image URL from item: ${item.image_url}`);
      });
      setResults(data);

    } catch (err) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("An unknown error occurred during scraping.");
      }
      console.error("Scraping error:", err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container">
      <h1>Product Scraper</h1>

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="productName">Product Name:</label>
          <input
            type="text"
            id="productName"
            value={productName}
            onChange={(e) => setProductName(e.target.value)}
            placeholder="e.g., iPhone 15 Pro"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="scrapingMethod">Scraping Method:</label>
          <select
            id="scrapingMethod"
            value={scrapingMethod}
            onChange={(e) => setScrapingMethod(e.target.value)}
          >
            {SCRAPING_METHODS.map((method) => (
              <option key={method.value} value={method.value}>
                {method.label}
              </option>
            ))}
          </select>
        </div>

        <button type="submit" disabled={isLoading}>
          {isLoading ? "Scraping..." : "Scrape"}
        </button>
      </form>

      {error && <p className="error-message">{error}</p>}

      {isLoading && <p className="loading-message">Fetching data, please wait...</p>}

      {results.length > 0 && !isLoading && (
        <>
          <h2>Scraping Results for "{productName}" ({SCRAPING_METHODS.find(m => m.value === scrapingMethod)?.label})</h2>
          <table className="results-table">
            <thead>
              <tr>
                {/* MODIFIED: Added Image header as the first column */}
                <th>Image</th>
                <th>Title</th>
                <th>Price</th>
                <th>Source</th>
                <th>Avg. Rating</th>
                <th>URL</th>
              </tr>
            </thead>
            <tbody>
              {results.map((item, index) => (
                <tr key={index}>
                  {/* MODIFIED: Added <td> for the image */}
                  <td>
                    {item.image_url ? (
                      <img
                        src={item.image_url}
                        alt={item.title || "Product image"} // Use item title as alt text or a generic fallback
                        style={{ maxWidth: "100px", maxHeight: "100px", objectFit: "contain" }} // Basic styling
                      />
                    ) : (
                      "N/A" // Display N/A if no image URL
                    )}
                  </td>
                  <td>{item.title}</td>
                  <td>{item.price || "N/A"}</td>
                  <td>{item.source}</td>
                  <td>{item.average_rating || "N/A"}</td>
                  <td>
                    {item.url ? (
                      <a href={item.url} target="_blank" rel="noopener noreferrer">
                        Link
                      </a>
                    ) : (
                      "N/A"
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {!isLoading && results.length === 0 && productName && !error && (
         <p>No results found for "{productName}" using the selected method. Or the initial state before first search.</p>
      )}
    </div>
  );
}