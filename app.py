
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import re
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from analyser import analyse_review


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Zomato Review Analyser",
    page_icon="🍽️",
    layout="wide"
)


# ---------------- DARK THEME CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #0e1117;
    color: white;
}

h1, h2, h3 {
    color: #ffffff;
}

p, label {
    color: #d1d5db;
}

div.stButton > button {
    background-color: #ff4b4b;
    color: white;
    border-radius: 10px;
    height: 45px;
    font-weight: bold;
    border: none;
}

div.stButton > button:hover {
    background-color: #e63946;
    color: white;
}

textarea {
    background-color: #1e293b !important;
    color: white !important;
}

.metric-card {
    background-color: #1e293b;
    padding: 22px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid #334155;
}

.metric-value {
    font-size: 32px;
    font-weight: bold;
    color: white;
}

.metric-label {
    font-size: 15px;
    color: #cbd5e1;
}

.review-card {
    background-color: #1e293b;
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 15px;
    border: 1px solid #334155;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🍽️ Zomato / Swiggy Review Analyser")

st.write(
    "Analyse restaurant reviews using "
    "Ollama AI and understand customer satisfaction."
)

st.divider()


# ---------------- REVIEW INPUT ----------------

st.subheader("📝 Enter Restaurant Reviews")


# Review input options

input_method = st.radio(
    "Choose Review Input Method",
    ["Manual Entry", "Upload CSV File"],
    horizontal=True
)

reviews = ""

if input_method == "Manual Entry":

    reviews = st.text_area(
        "Enter one review per line",
        placeholder="Enter restaurant reviews here...",
        height=200
    )

else:

    uploaded_file = st.file_uploader(
        "Upload Restaurant Reviews CSV",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            uploaded_df = pd.read_csv(uploaded_file)

            st.write("CSV Preview")
            st.dataframe(uploaded_df.head())

            review_column = st.selectbox(
                "Select the column containing reviews",
                uploaded_df.columns
            )

            reviews = "\n".join(
                uploaded_df[review_column]
                .dropna()
                .astype(str)
                .tolist()
            )

            st.success(
                f"{len(uploaded_df[review_column].dropna())} reviews loaded!"
            )

        except Exception as error:

            st.error(f"Unable to read CSV: {error}")



# ---------------- SENTIMENT EXTRACTION ----------------

def get_sentiment(result):

    match = re.search(
        r"Sentiment\s*:\s*(Positive|Negative|Mixed)",
        result,
        re.IGNORECASE
    )

    if match:
        return match.group(1).capitalize()

    return "Unknown"


# ---------------- PDF GENERATION ----------------

def create_pdf(data):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "Zomato / Swiggy Review Analysis Report",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 20))

    total = len(data)

    positive = sum(
        1 for item in data
        if item["Sentiment"] == "Positive"
    )

    negative = sum(
        1 for item in data
        if item["Sentiment"] == "Negative"
    )

    mixed = sum(
        1 for item in data
        if item["Sentiment"] == "Mixed"
    )

    summary = [
        ["Total Reviews", "Positive", "Negative", "Mixed"],
        [str(total), str(positive), str(negative), str(mixed)]
    ]

    table = Table(summary)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(table)

    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph("Individual Review Analysis", styles["Heading2"])
    )

    elements.append(Spacer(1, 10))

    for number, item in enumerate(data, start=1):

        elements.append(
            Paragraph(
                f"<b>Review {number}</b>",
                styles["Heading3"]
            )
        )

        elements.append(
            Paragraph(
                item["Review"],
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"<b>Sentiment:</b> {item['Sentiment']}",
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"<b>AI Explanation:</b> {item['Explanation']}",
                styles["BodyText"]
            )
        )

        elements.append(Spacer(1, 15))

    document.build(elements)

    buffer.seek(0)

    return buffer


# ---------------- ANALYSE BUTTON ----------------

if st.button("🔍 Analyse Reviews", use_container_width=True):

    if reviews.strip():

        review_list = [
            review.strip()
            for review in reviews.split("\n")
            if review.strip()
        ]

        results = []

        progress = st.progress(0)

        status = st.empty()

        for number, review in enumerate(review_list, start=1):

            status.write(
                f"🤖 Analysing review {number} of {len(review_list)}..."
            )

            try:

                ai_result = analyse_review(review)

                sentiment = get_sentiment(ai_result)

                explanation_match = re.search(
                    r"Explanation\s*:\s*(.*)",
                    ai_result,
                    re.IGNORECASE | re.DOTALL
                )

                explanation = (
                    explanation_match.group(1).strip()
                    if explanation_match
                    else ai_result
                )

                results.append({
                    "Review": review,
                    "Sentiment": sentiment,
                    "Explanation": explanation
                })

            except Exception as error:

                st.error(f"Review {number} failed: {error}")

            progress.progress(number / len(review_list))

        status.success("✅ Review analysis completed!")

        st.session_state["analysis_results"] = results

    else:

        st.warning("Please enter some reviews.")


# ---------------- DISPLAY DASHBOARD ----------------

if "analysis_results" in st.session_state:

    data = st.session_state["analysis_results"]

    if data:

        df = pd.DataFrame(data)

        total = len(df)

        positive = (df["Sentiment"] == "Positive").sum()

        negative = (df["Sentiment"] == "Negative").sum()

        mixed = (df["Sentiment"] == "Mixed").sum()

        unknown = (df["Sentiment"] == "Unknown").sum()

        st.divider()

        st.header("📊 Sentiment Dashboard")

        st.caption("Overview of customer feedback")

        # ---------------- KPI CARDS ----------------

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total}</div>
                <div class="metric-label">Total Reviews</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{positive}</div>
                <div class="metric-label">😊 Positive</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{negative}</div>
                <div class="metric-label">😞 Negative</div>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{mixed}</div>
                <div class="metric-label">😐 Mixed</div>
            </div>
            """, unsafe_allow_html=True)

        if unknown:
            st.warning(
                f"{unknown} review(s) could not be classified."
            )

        st.divider()

        # ---------------- CHARTS ----------------

        st.header("📈 Sentiment Visualisation")

        chart1, chart2 = st.columns(2)

        sentiment_counts = df[
            df["Sentiment"].isin(
                ["Positive", "Negative", "Mixed"]
            )
        ]["Sentiment"].value_counts()

        with chart1:

            st.subheader("Sentiment Distribution")

            if not sentiment_counts.empty:

                fig, ax = plt.subplots(figsize=(6, 5))

                fig.patch.set_facecolor("#1e293b")
                ax.set_facecolor("#1e293b")

                ax.pie(
                    sentiment_counts.values,
                    labels=sentiment_counts.index,
                    autopct="%1.1f%%",
                    startangle=90,
                    textprops={"color": "white"}
                )

                st.pyplot(fig)

                plt.close(fig)

            else:
                st.info("No classified reviews available.")

        with chart2:

            st.subheader("Sentiment Comparison")

            fig, ax = plt.subplots(figsize=(6, 5))

            fig.patch.set_facecolor("#1e293b")
            ax.set_facecolor("#1e293b")

            categories = ["Positive", "Negative", "Mixed"]

            counts = [
                positive,
                negative,
                mixed
            ]

            bars = ax.bar(
                categories,
                counts
            )

            ax.set_ylabel(
                "Number of Reviews",
                color="white"
            )

            ax.tick_params(colors="white")

            ax.set_title(
                "Customer Sentiment",
                color="white"
            )

            for bar in bars:

                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height(),
                    str(int(bar.get_height())),
                    ha="center",
                    va="bottom",
                    color="white"
                )

            st.pyplot(fig)

            plt.close(fig)

        st.divider()

        


# ---------------- SEARCH AND FILTER REVIEWS ----------------

st.header("🔎 Search and Filter Reviews")

if "analysis_results" in st.session_state and st.session_state["analysis_results"]:

    # Retrieve analysed reviews
    data = st.session_state["analysis_results"]

    df = pd.DataFrame(data)

    search_text = st.text_input(
        "Search reviews",
        placeholder="Search by keywords..."
    )

    sentiment_filter = st.selectbox(
        "Filter by Sentiment",
        ["All", "Positive", "Negative", "Mixed", "Unknown"]
    )

    # Create a copy of the original DataFrame
    filtered_df = df.copy()

    # Search reviews
    if search_text.strip():

        filtered_df = filtered_df[
            filtered_df["Review"].astype(str).str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ]

    # Filter by sentiment
    if sentiment_filter != "All":

        filtered_df = filtered_df[
            filtered_df["Sentiment"] == sentiment_filter
        ]

    st.write(f"Showing {len(filtered_df)} reviews")

    # Display filtered reviews
    for number, (_, item) in enumerate(
        filtered_df.iterrows(),
        start=1
    ):

        with st.expander(
            f"Review {number} - {item['Sentiment']}"
        ):

            st.write("**Customer Review:**")
            st.write(item["Review"])

            if item["Sentiment"] == "Positive":
                st.success("😊 Positive Sentiment")

            elif item["Sentiment"] == "Negative":
                st.error("😞 Negative Sentiment")

            elif item["Sentiment"] == "Mixed":
                st.warning("😐 Mixed Sentiment")

            else:
                st.info("Unknown Sentiment")

            st.write("**AI Explanation:**")
            st.write(item["Explanation"])

    if filtered_df.empty:
        st.warning("No matching reviews found.")

else:
    st.info("Please enter or upload reviews and click Analyse Reviews first.")


# ---------------- PDF DOWNLOAD ----------------

st.divider()

st.header("📥 Download Report")

if "analysis_results" in st.session_state and st.session_state["analysis_results"]:

    data = st.session_state["analysis_results"]

    pdf_file = create_pdf(data)

    st.download_button(
        label="📄 Download PDF Report",
        data=pdf_file,
        file_name="Zomato_Review_Analysis_Report.pdf",
        mime="application/pdf",
        use_container_width=True
    )

else:
    st.info("Analyse some reviews before downloading the PDF report.")

st.success("Your review analysis dashboard is ready!")
