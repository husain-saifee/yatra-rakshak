import React, { useState, useEffect } from "react";
import { getMyProfile } from "../services/api";
import { formatShortDate } from "../utils/formatters";
import Spinner from "../components/common/Spinner";
import styles from "./ProfilePage.module.css";

const ProfilePage = () => {
  const [profile, setProfile] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await getMyProfile();
        setProfile(response.data);
      } catch (error) {
        console.error("Failed to fetch profile", error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchProfile();
  }, []);

  if (isLoading) {
    return <Spinner />;
  }

  if (!profile) {
    return <div className={styles.container}>Could not load profile.</div>;
  }

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>My Digital Profile</h1>
      <div className={styles.card}>
        <div className={styles.section}>
          <h2>Personal &amp; Digital ID Verification</h2>
          <p><strong>Name:</strong> {profile.name}</p>
          <p><strong>Email:</strong> {profile.email}</p>
          <p><strong>{profile.kyc_type}:</strong> {profile.kyc_masked}</p>
          <p>
            <strong>ID Validity:</strong> {formatShortDate(profile.valid_from)} —{" "}
            {formatShortDate(profile.valid_until)}
          </p>
          <p>
            <strong>Safety Score:</strong> {profile.safety_score}/100 &bull;{" "}
            {profile.chain_valid ? "Ledger Verified" : "Verification Pending"}
          </p>
        </div>

        <div className={styles.section}>
          <h2>Trip Itinerary</h2>
          <p>{profile.itinerary?.plan || "No itinerary recorded."}</p>
        </div>

        <div className={styles.section}>
          <h2>Emergency Contacts</h2>
          <ul>
            {(profile.emergency_contacts || []).map((contact, index) => (
              <li key={index}>
                <strong>
                  {contact.name}
                  {contact.relation ? ` (${contact.relation})` : ""}:
                </strong>{" "}
                {contact.phone}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default ProfilePage;
