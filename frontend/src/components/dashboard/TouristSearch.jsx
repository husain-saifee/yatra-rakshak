import React, { useState } from "react";
import { FaSearch } from "react-icons/fa";
import { toast } from "react-toastify";
import { searchTourists } from "../../services/api";
import { formatDateTime, formatLocationCoords } from "../../utils/formatters";
import styles from "./TouristSearch.module.css";

const TouristSearch = () => {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searched, setSearched] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) {
      toast.warn("Please enter a name or email to search.");
      return;
    }
    setIsLoading(true);
    try {
      const response = await searchTourists(query);
      setResults(response.data || []);
    } catch (error) {
      toast.error("Search failed.");
      console.error("Search error:", error);
    } finally {
      setSearched(true);
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.card}>
      <h3 className={styles.title}>Search Tourist</h3>
      <form onSubmit={handleSearch} className={styles.searchBox}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter tourist name or email..."
          disabled={isLoading}
        />
        <button type="submit" aria-label="Search" disabled={isLoading}>
          {isLoading ? <div className={styles.spinner} /> : <FaSearch />}
        </button>
      </form>
      <div className={styles.resultsContainer}>
        {searched && results.length === 0 && <p>No tourists found.</p>}
        {results.length > 0 && (
          <ul>
            {results.map((tourist) => (
              <li key={tourist.id} className={styles.resultItem}>
                <strong>{tourist.name}</strong> ({tourist.email})
                <br />
                <small>
                  Score: {tourist.safety_score}/100 ({tourist.status}) &bull; Coords:{" "}
                  {formatLocationCoords(tourist.last_known_location)}
                </small>
                <br />
                <small>
                  Last seen:{" "}
                  {tourist.last_known_location
                    ? formatDateTime(tourist.last_known_location.timestamp)
                    : "N/A"}
                </small>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

export default TouristSearch;
