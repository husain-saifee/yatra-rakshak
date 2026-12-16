import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import { registerTourist } from "../services/api";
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
  const navigate = useNavigate();

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleContactChange = (index, e) => {
    const { name, value } = e.target;
    const contacts = [...formData.emergency_contacts];
    contacts[index][name] = value;
    setFormData((prev) => ({ ...prev, emergency_contacts: contacts }));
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
      toast.error("Passwords do not match!");
      return;
    }
    try {
      await registerTourist(formData);
      toast.success("Registration successful! Please login.");
      navigate("/");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Registration failed.");
    }
  };

  return (
    <div
      className={`${styles.pageContainer} min-h-screen bg-slate-100 flex justify-center items-center py-12`}
    >
      <div className={`${styles.registrationCard} w-full max-w-3xl bg-white`}>
        <h2 className="text-2xl font-bold text-center mb-6">
          Create Tourist Account
        </h2>
        <form onSubmit={handleSubmit} className={styles.form}>
          {/* Personal Details */}
          <fieldset className={styles.fieldset}>
            <legend className={styles.legend}>Personal Details</legend>
            <div className={styles.grid}>
              <input
                name="name"
                placeholder="Full Name"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="email"
                type="email"
                placeholder="Email Address"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="password"
                type="password"
                placeholder="Password"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="confirmPassword"
                type="password"
                placeholder="Confirm Password"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
            </div>
          </fieldset>

          {/* Identity & Trip Details */}
          <fieldset className={styles.fieldset}>
            <legend className={styles.legend}>Identity & Trip Details</legend>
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
                placeholder="ID Number"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="visit_start_date"
                type="date"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <input
                name="visit_end_date"
                type="date"
                required
                onChange={handleInputChange}
                className={styles.inputField}
              />
              <textarea
                name="trip_itinerary"
                placeholder="Brief Trip Itinerary"
                required
                onChange={handleInputChange}
                className={`${styles.inputField} ${styles.fullWidth}`}
              />
            </div>
          </fieldset>

          {/* Emergency Contacts */}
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

          <button type="submit" className={styles.submitButton}>
            Create Account
          </button>
        </form>
      </div>
    </div>
  );
};

export default RegistrationPage;
