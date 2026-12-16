import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import { registerTourist } from "../services/api";
import { validateDateRange } from "../utils/formatters";
import styles from "./RegistrationPage.module.css";

const RegistrationPage = () => {
  const [formData, setFormData] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: "",
    kyc_type: "Aadhaar",
    kyc_number: "",
    trip_itinerary: "",
    visit_start_date: "",
    visit_end_date: "",
    emergency_contacts: [{ name: "", relation: "", phone: "" }],
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleContactChange = (index, e) => {
    const { name, value } = e.target;
    setFormData((prev) => {
      const contacts = prev.emergency_contacts.map((c, idx) =>
        idx === index ? { ...c, [name]: value } : c
      );
      return { ...prev, emergency_contacts: contacts };
    });
  };

  const addContact = () => {
    setFormData((prev) => ({
      ...prev,
      emergency_contacts: [
        ...prev.emergency_contacts,
        { name: "", relation: "", phone: "" },
      ],
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.confirmPassword) {
      toast.error("Passwords do not match.");
      return;
    }
    if (!validateDateRange(formData.visit_start_date, formData.visit_end_date)) {
      toast.error("Visit end date must be on or after the start date.");
      return;
    }

    setIsSubmitting(true);
    try {
      const { confirmPassword: _confirmPassword, ...payload } = formData;
      await registerTourist(payload);
      toast.success("Digital Tourist ID issued! Please sign in.");
      navigate("/login");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Registration failed.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={styles.pageContainer}>
      <div className={styles.registrationCard}>
        <div className={styles.header}>
          <h1 className={styles.title}>Create Digital Tourist ID</h1>
          <p className={styles.subtitle}>
            Register your travel itinerary and emergency contacts with YatraRakshak
          </p>
        </div>

        <form onSubmit={handleSubmit} className={styles.form}>
          <fieldset className={styles.fieldset}>
            <legend className={styles.legend}>Personal Details</legend>
            <div className={styles.grid}>
              <input
                name="name"
                placeholder="Full Name"
                required
                value={formData.name}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="email"
                type="email"
                placeholder="Email Address"
                required
                value={formData.email}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="password"
                type="password"
                placeholder="Password"
                required
                minLength={6}
                value={formData.password}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="confirmPassword"
                type="password"
                placeholder="Confirm Password"
                required
                minLength={6}
                value={formData.confirmPassword}
                onChange={handleInputChange}
                className={styles.inputField}
              />
            </div>
          </fieldset>

          <fieldset className={styles.fieldset}>
            <legend className={styles.legend}>Identity &amp; Trip Details</legend>
            <div className={styles.grid}>
              <select
                name="kyc_type"
                value={formData.kyc_type}
                onChange={handleInputChange}
                className={styles.inputField}
              >
                <option value="Aadhaar">Aadhaar</option>
                <option value="Passport">Passport</option>
              </select>
              <input
                name="kyc_number"
                placeholder="ID Number (hashed before storage)"
                required
                value={formData.kyc_number}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="visit_start_date"
                type="date"
                required
                value={formData.visit_start_date}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="visit_end_date"
                type="date"
                required
                value={formData.visit_end_date}
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <textarea
                name="trip_itinerary"
                placeholder="Brief Trip Itinerary (e.g. Guwahati -> Shillong -> Cherrapunji)"
                required
                rows={3}
                value={formData.trip_itinerary}
                onChange={handleInputChange}
                className={`${styles.inputField} ${styles.fullWidth}`}
              />
            </div>
          </fieldset>

          <fieldset className={styles.fieldset}>
            <legend className={styles.legend}>Emergency Contacts</legend>
            {formData.emergency_contacts.map((contact, index) => (
              <div key={index} className={styles.contactGrid}>
                <input
                  name="name"
                  placeholder="Contact Name"
                  required
                  value={contact.name}
                  onChange={(e) => handleContactChange(index, e)}
                  className={styles.inputField}
                />
                <input
                  name="relation"
                  placeholder="Relation"
                  required
                  value={contact.relation}
                  onChange={(e) => handleContactChange(index, e)}
                  className={styles.inputField}
                />
                <input
                  name="phone"
                  placeholder="Phone Number"
                  required
                  value={contact.phone}
                  onChange={(e) => handleContactChange(index, e)}
                  className={styles.inputField}
                />
              </div>
            ))}
            <button
              type="button"
              onClick={addContact}
              className={styles.addContactButton}
            >
              + Add Another Contact
            </button>
          </fieldset>

          <button
            type="submit"
            disabled={isSubmitting}
            className={styles.submitButton}
          >
            {isSubmitting ? "Issuing Digital ID..." : "Create Account"}
          </button>

          <p className={styles.backLink}>
            Already registered? <Link to="/login">Sign in</Link>
          </p>
        </form>
      </div>
    </div>
  );
};

export default RegistrationPage;
