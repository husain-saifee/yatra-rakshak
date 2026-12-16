import React, { useState, useEffect } from 'react';
import { getMyProfile } from '../services/api';
import styles from './ProfilePage.module.css';
import Spinner from '../components/common/Spinner';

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
            <h1 className={styles.title}>My Profile</h1>
            <div className={styles.card}>
                <div className={styles.section}>
                    <h2>Personal Information</h2>
                    <p><strong>Name:</strong> {profile.name}</p>
                    <p><strong>Email:</strong> {profile.email}</p>
                </div>
                <div className={styles.section}>
                    <h2>Trip Itinerary</h2>
                    <p>{profile.itinerary.plan}</p>
                </div>
                <div className={styles.section}>
                    <h2>Emergency Contacts</h2>
                    <ul>
                        {profile.emergency_contacts.map((contact, index) => (
                            <li key={index}>
                                <strong>{contact.name} ({contact.relation}):</strong> {contact.phone}
                            </li>
                        ))}
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default ProfilePage;
