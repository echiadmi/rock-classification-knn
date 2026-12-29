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
