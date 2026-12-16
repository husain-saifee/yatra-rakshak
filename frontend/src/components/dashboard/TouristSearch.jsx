import React, { useState } from 'react';
import { FaSearch } from 'react-icons/fa';
import { searchTourists } from '../../services/api';
import styles from './TouristSearch.module.css';
import { toast } from 'react-toastify';

const TouristSearch = () => {
    const [query, setQuery] = useState('');
    const [results, setResults] = useState([]);
    const [searched, setSearched] = useState(false);
    const [isLoading, setIsLoading] = useState(false);

    const handleSearch = async (e) => {
        e.preventDefault();
        if (!query.trim()) {
            toast.warn("Please enter a name to search.");
            return;
        }
        setIsLoading(true);
        try {
            const response = await searchTourists(query);
            setResults(response.data);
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
                    placeholder="Enter Name..."
                    disabled={isLoading}
                />
                <button type="submit" aria-label="Search" disabled={isLoading}>
                    {isLoading ? <div className={styles.spinner}></div> : <FaSearch />}
                </button>
            </form>
            <div className={styles.resultsContainer}>
                {searched && results.length === 0 && <p>No tourists found.</p>}
                {results.length > 0 && (
                    <ul>
                        {results.map(tourist => (
                            <li key={tourist.id} className={styles.resultItem}>
                                <strong>{tourist.name}</strong> ({tourist.email})
                                <br />
                                <small>Last seen: {tourist.last_known_location ? new Date(tourist.last_known_location.timestamp).toLocaleString() : 'N/A'}</small>
                            </li>
                        ))}
                    </ul>
                )}
            </div>
        </div>
    );
};

export default TouristSearch;