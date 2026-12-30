
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Building2, CheckCircle2, Send } from "lucide-react";
import { enquiryApi, errorMessage } from "../lib/api";
import type { EnquiryType } from "../types";

export default function PublicEnquiry() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [reference, setReference] = useState("");
  const [type, setType] = useState<EnquiryType>("rental");
  const [message, setMessage] = useState("");

  const mutation = useMutation({
    mutationFn: () =>
      enquiryApi.create({
        customer_name: name.trim(),
        email: email.trim() || null,
        phone: phone.trim() || null,
        property_reference: reference.trim() || null,
        enquiry_type: type,
        message: message.trim(),
      }),
    onSuccess: () => {
      setName("");
      setEmail("");
      setPhone("");
      setReference("");
      setType("rental");
      setMessage("");
    },
  });

  const valid =
    name.trim().length >= 2 &&
    (email.trim().length > 0 || phone.trim().length > 0) &&
    message.trim().length >= 10;

  if (mutation.isSuccess) {
    return (
      <main className="public-page">
        <section className="public-card public-success">
          <CheckCircle2 size={48} />
          <h1>Enquiry submitted</h1>
          <p>
            Thank you for contacting us. Your enquiry has been
            received and will be reviewed by our team.
          </p>
          <button
            className="button button-primary"
            onClick={() => mutation.reset()}
          >
            Submit another enquiry
          </button>
        </section>
      </main>
    );
  }

  return (
    <main className="public-page">
      <header className="public-header">
        <div className="public-brand">
          <Building2 size={24} />
          <span>EstateFlow <strong>AI</strong></span>
        </div>
        <span>Property enquiries made simpler</span>
      </header>

      <section className="public-hero">
        <div className="eyebrow">YOUR NEXT PROPERTY STARTS HERE</div>
        <h1>Tell us what you're looking for.</h1>
        <p>
          Whether you're looking to rent or buy, submit your
          enquiry and our property team will review your
          requirements.
        </p>
      </section>

      <section className="public-card">
        <div className="panel-heading">
          <div>
            <h2>Submit a property enquiry</h2>
            <p>Fields marked with * are required.</p>
          </div>
        </div>

        <form
          className="page-stack"
          onSubmit={(event) => {
            event.preventDefault();
            mutation.mutate();
          }}
        >
          <div className="form-section-title">
            <span>01</span>
            <div>
              <h2>Your contact details</h2>
              <p>Provide at least one contact method.</p>
            </div>
          </div>

          <div className="form-grid">
            <label className="field full">
              <span>Full name *</span>
              <input
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Your full name"
              />
            </label>

            <label className="field">
              <span>Email address</span>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
              />
            </label>

            <label className="field">
              <span>Phone number</span>
              <input
                type="tel"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="Your phone number"
              />
            </label>
          </div>

          <div className="form-divider" />

          <div className="form-section-title">
            <span>02</span>
            <div>
              <h2>Property requirements</h2>
              <p>Tell us about the property you need.</p>
            </div>
          </div>

          <div className="field">
            <span>What are you interested in? *</span>
            <div className="choice-row">
              <button
                type="button"
                className={`choice ${type === "rental" ? "selected" : ""}`}
                onClick={() => setType("rental")}
              >
                Renting
              </button>
              <button
                type="button"
                className={`choice ${type === "sales" ? "selected" : ""}`}
                onClick={() => setType("sales")}
              >
                Buying
              </button>
            </div>
          </div>

          <label className="field">
            <span>Property reference <em>Optional</em></span>
            <input
              value={reference}
              onChange={(e) => setReference(e.target.value)}
              placeholder="If you have a property reference"
            />
          </label>

          <label className="field">
            <span>Tell us what you're looking for *</span>
            <textarea
              required
              minLength={10}
              rows={6}
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Describe your budget, preferred location, property type, requirements and any other details..."
            />
          </label>

          <div className="notice notice-soft">
            Your enquiry will be processed to help our property
            team understand your requirements. AI-generated
            information is subject to human review.
          </div>

          {mutation.isError && (
            <div className="alert alert-error">
              {errorMessage(mutation.error)}
            </div>
          )}

          <button
            className="button button-primary public-submit"
            disabled={!valid || mutation.isPending}
          >
            <Send size={16} />
            {mutation.isPending
              ? "Submitting..."
              : "Submit my enquiry"}
          </button>
        </form>
      </section>

      <footer className="public-footer">
        EstateFlow AI · Property enquiry management
      </footer>
    </main>
  );
}
