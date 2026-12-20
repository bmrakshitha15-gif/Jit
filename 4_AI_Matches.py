
import streamlit as st
import os

from database import get_all_items
from matching import calculate_similarity


st.set_page_config(
    page_title="AI Image Matches",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI-Based Image Matching")
st.write("Find lost items by comparing uploaded images.")

st.divider()

# Similarity threshold
threshold = st.slider(
    "Minimum Similarity Percentage",
    min_value=50,
    max_value=100,
    value=70
)

# Fetch items from database
items = get_all_items()

lost_items = [
    item for item in items
    if str(item[8]).lower() == "lost"
    and str(item[9]).lower() == "active"
]

found_items = [
    item for item in items
    if str(item[8]).lower() == "found"
    and str(item[9]).lower() == "active"
]

st.subheader("Matching Results")

matches = []

# Compare lost and found image hashes
for lost in lost_items:

    for found in found_items:

        lost_hash = lost[10]
        found_hash = found[10]

        if lost_hash and found_hash:

            similarity = calculate_similarity(
                lost_hash,
                found_hash
            )

            if similarity >= threshold:

                matches.append(
                    (similarity, lost, found)
                )

# Sort by highest similarity
matches.sort(
    key=lambda x: x[0],
    reverse=True
)

# Display results
if matches:

    st.success(
        f"{len(matches)} possible matches found!"
    )

    for similarity, lost, found in matches:

        with st.container(border=True):

            st.subheader(
                f"Similarity: {similarity}%"
            )

            if similarity >= 85:
                st.success("High Match")

            elif similarity >= 70:
                st.warning("Possible Match")

            else:
                st.info("Low Match")

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### 🔴 Lost Item")

                st.write("Name:", lost[1])
                st.write("Category:", lost[2])
                st.write("Location:", lost[4])
                st.write("Date:", lost[5])

                if lost[7] and os.path.isfile(lost[7]):
                    st.image(
                        lost[7],
                        use_container_width=True
                    )
                else:
                    st.info("Lost item image unavailable")

            with col2:

                st.markdown("### 🟢 Found Item")

                st.write("Name:", found[1])
                st.write("Category:", found[2])
                st.write("Location:", found[4])
                st.write("Date:", found[5])

                if found[7] and os.path.isfile(found[7]):
                    st.image(
                        found[7],
                        use_container_width=True
                    )
                else:
                    st.info("Found item image unavailable")

            st.write("Lost item contact:", lost[6])
            st.write("Found item contact:", found[6])

else:

    st.warning(
        "No matching items found. Try lowering the similarity threshold."
    )

st.divider()

st.caption(
    "AI matching uses Perceptual Hashing (pHash) "
    "to compare lost and found item images."
)
