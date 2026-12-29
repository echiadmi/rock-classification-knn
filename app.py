```python
**الجزء 2 من 3:**

```python
**الجزء 3 من 3:**

```python
        with st.spinner(
            "Analyzing your rock. Please wait..."
        ):

            try:

                # ----------------------------------
                # STEP 1: KNN CLASSIFICATION
                # ----------------------------------

                img = np.array(image)

                img = cv2.cvtColor(
                    img,
                    cv2.COLOR_RGB2BGR
                )

                # Preserve the original feature extraction
                img = cv2.resize(img, (128, 128))

                hsv = cv2.cvtColor(
                    img,
                    cv2.COLOR_BGR2HSV
                )

                hist = cv2.calcHist(
                    [hsv],
                    [0, 1, 2],
                    None,
                    [8, 8, 8],
                    [0, 180, 0, 256, 0, 256]
                )

                hist = cv2.normalize(
                    hist,
                    hist
                ).flatten()

                features = hist.reshape(1, -1)

                features_scaled = scaler.transform(
                    features
                )

                knn_prediction = knn_model.predict(
                    features_scaled
                )[0]

                probabilities = knn_model.predict_proba(
                    features_scaled
                )[0]

                confidence = float(
                    np.max(probabilities) * 100
                )

                # ----------------------------------
                # STEP 2: COLLECT CRITERIA
                # ----------------------------------

                criteria = {
                    "Image filename": uploaded_file.name,
                    "Color": color,
                    "Texture": texture,
                    "Grain size": grain_size,
                    "Visible minerals": (
                        ", ".join(minerals)
                        if minerals
                        else "Not specified"
                    ),
                    "Hardness": hardness,
                    "Geological structure": structure,
                    "Reaction with dilute HCl": acid_reaction,
                    "Magnetic properties": magnetism,
                    "Geological setting": geological_setting,
                    "Fossils": fossils,
                    "Luster": luster,
                    "Cleavage": cleavage,
                    "Fracture": fracture,
                    "Weathering / alteration": weathering,
                    "Grain sorting": sorting,
                    "Grain / clast roundness": roundness,
                    "Porosity": porosity,
                    "Veins / secondary features": veins,
                    "Relative density (field estimate)": density,
                    "Other field test": field_test,
                    "Additional observations": (
                        additional_observations.strip()
                        if additional_observations.strip()
                        else "Not specified"
                    )
                }

                criteria_text = "\n".join(
                    f"- {key}: {value}"
                    for key, value in criteria.items()
                )

                # ----------------------------------
                # STEP 3: GEOLOGICAL AI ANALYSIS
                # ----------------------------------

                api_key = st.secrets["GEMINI_API_KEY"]

                client = genai.Client(
                    api_key=api_key
                )

                model_name = st.secrets.get(
                    "GEMINI_MODEL",
                    "gemini-3.1-flash-lite"
                )

                prompt = f"""
You are ABDEL AI, a professional geological rock analysis assistant for the GMH Rock Classification academic project.

Analyze the uploaded rock image together with every geological observation supplied below.

GEOLOGICAL OBSERVATIONS:
{criteria_text}

Prepare a detailed, scientifically cautious technical report in English with clear headings and the following sections:

1. EXECUTIVE SUMMARY
   State the most likely rock identification, rock family, strongest evidence and principal uncertainty.

2. ROCK IDENTIFICATION AND CLASSIFICATION
   Give the most likely rock name and reasonable alternatives. Classify it as igneous, sedimentary or metamorphic and explain the evidence. Compare the KNN family result with your image-based interpretation; discuss discrepancies without forcing agreement.

3. MACROSCOPIC DESCRIPTION
   Describe colour, texture, grain size, visible structures, fabric, layering, vesicles, fractures, veins, fossils and weathering only where visible or reported. Distinguish image observations from user-entered field observations.

4. MINERALOGICAL INTERPRETATION
   Discuss possible minerals and their diagnostic visual clues, including luster, cleavage and fracture where relevant. Label mineral identifications as tentative unless independently confirmed. Do not claim exact composition from a photograph.

5. PETROGRAPHIC AND TEXTURAL INTERPRETATION
   Discuss grain relationships, sorting, roundness, matrix/cement, porosity and possible secondary alteration where relevant. Explain which observations support each interpretation.

6. GEOLOGICAL FORMATION AND SETTING
   Explain plausible formation processes. For igneous rocks, consider intrusive/extrusive origin and cooling texture; for sedimentary rocks, consider source, transport, deposition and diagenesis; for metamorphic rocks, consider metamorphic processes and fabric. Do not invent a precise locality or tectonic setting.

7. EVIDENCE AND UNCERTAINTY
   Separate supporting observations, conflicting observations and missing information. Give a qualitative confidence level (low, moderate or high) and explain it. Do not equate this with the KNN probability score.

8. RECOMMENDED CONFIRMATION TESTS
   Recommend only relevant next steps, such as hand-lens examination, scratch/hardness test, streak, acid test, density measurement, thin-section petrography, XRD or XRF. Explain what each suggested test could establish.

9. FINAL GEOLOGICAL CONCLUSION
   Provide a concise synthesis and state what can and cannot be concluded from the available evidence.

SCIENTIFIC REQUIREMENTS:
- Never invent observations or test results.
- Treat the listed criteria as user-provided observations, not independently verified facts.
- Image analysis cannot measure Mohs hardness, density or exact mineral composition.
- Do not infer precise geographic origin without evidence.
- Distinguish visual inference from laboratory-confirmed identification.
- KNN model score is a model output, not geological certainty.
- If evidence is insufficient or contradictory, say so explicitly.
- Use professional geological vocabulary and explain technical terms where helpful.
"""

                image_bytes = uploaded_file.getvalue()

                mime_type = (
                    uploaded_file.type
                    or "image/jpeg"
                )

                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        prompt,
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=mime_type
                        )
                    ]
                )

                # ----------------------------------
                # STEP 4: DISPLAY COMPLETE RESULTS
                # ----------------------------------

                st.success(
                    "Rock analysis completed successfully!"
                )

                if response.text:
                    # Save a user-friendly record in the current session history.
                    st.session_state.analysis_history.append({
                        "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "Rock family": str(knn_prediction),
                        "Image": uploaded_file.name,
                        "Criteria": criteria.copy(),
                        "Analysis": response.text
                    })

                    st.markdown("---")
                    st.markdown("## GEOLOGICAL ANALYSIS RESULT")
                    st.markdown(response.text)

                    # Generate the PDF separately so a PDF problem does not
                    # hide a successful KNN + Gemini geological analysis.
                    try:
                        pdf_file = create_geological_pdf(
                            image_bytes=image_bytes,
                            criteria=criteria,
                            prediction=knn_prediction,
                            confidence=confidence,
                            analysis=response.text
                        )

                        st.write("")
                        st.download_button(
                            label="DOWNLOAD GEOLOGICAL REPORT PDF",
                            data=pdf_file,
                            file_name="GMH_Professional_Geological_Analysis_Report.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as pdf_error:
                        st.error(f"PDF generation failed: {pdf_error}")
                else:
                    st.warning(
                        "The analysis returned an empty result. Please try again."
                    )

            except KeyError:
                st.error(
                    "GEMINI_API_KEY is missing. "
                    "Please check Streamlit Secrets."
                )

            except Exception as e:
                st.error(
                    "We could not complete the analysis. Please try again in a moment."
                )
                st.exception(e)


# ==========================================
# ANALYSIS HISTORY, STATISTICS AND CSV EXPORT
# ==========================================

st.markdown("---")
st.markdown("## ANALYSIS HISTORY")

history = st.session_state.analysis_history

if history:
    total_analyses = len(history)
    family_counts = {
        "Igneous": sum(1 for item in history if item["Rock family"] == "Igneous"),
        "Sedimentary": sum(1 for item in history if item["Rock family"] == "Sedimentary"),
        "Metamorphic": sum(1 for item in history if item["Rock family"] == "Metamorphic")
    }

    st.markdown("### STATISTICS")
    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric("Total analyses", total_analyses)
    stat2.metric("Igneous", family_counts["Igneous"])
    stat3.metric("Sedimentary", family_counts["Sedimentary"])
    stat4.metric("Metamorphic", family_counts["Metamorphic"])

    st.markdown("### PREVIOUS ANALYSES")
    history_table = [
        {
            "Date": item["Date"],
            "Rock family": item["Rock family"],
            "Image": item["Image"]
        }
        for item in reversed(history)
    ]
    st.dataframe(history_table, use_container_width=True, hide_index=True)

    csv_buffer = io.StringIO()
    csv_fields = ["Date", "Rock family", "Image", "Criteria", "Analysis"]
    writer = csv.DictWriter(csv_buffer, fieldnames=csv_fields)
    writer.writeheader()

    for item in history:
        writer.writerow({
            "Date": item["Date"],
            "Rock family": item["Rock family"],
            "Image": item["Image"],
            "Criteria": " | ".join(
                f"{key}: {value}" for key, value in item["Criteria"].items()
            ),
            "Analysis": item["Analysis"]
        })

    st.download_button(
        label="DOWNLOAD ANALYSIS HISTORY (CSV)",
        data="\ufeff" + csv_buffer.getvalue(),
        file_name="GMH_Analysis_History.csv",
        mime="text/csv",
        use_container_width=True
    )
else:
    st.info("No analyses have been completed in this session yet.")


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

# Footer uses native Streamlit text so HTML tags can never appear as raw text.
st.markdown("### GMH")
st.markdown("**Academic Project**")
st.markdown("**Project members:** Abdeljalil Echiadmi and Walid Et-tatta")
st.caption("AI-Assisted Rock Classification")
