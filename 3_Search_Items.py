from auth import require_login
require_login()
import streamlit as st
from database import create_table, get_all_items
from matching import calculate_similarity

st.title("🔍 Search Lost and Found Items")

create_table()

items = get_all_items()

lost_items = [
    i for i in items
    if i[8] == "Lost" and i[9] == "Active"
]

found_items = [
    i for i in items
    if i[8] == "Found" and i[9] == "Active"
]

search_type = st.selectbox(
    "What are you searching for?",
    ["Lost Items", "Found Items", "All Items"]
)

search_name = st.text_input("Search by item name")

if search_type == "Lost Items":
    selected_items = lost_items

elif search_type == "Found Items":
    selected_items = found_items

else:
    selected_items = [
        i for i in items if i[9] == "Active"
    ]

if search_name:
    selected_items = [
        i for i in selected_items
        if search_name.lower() in i[1].lower()
    ]

st.subheader("Search Results")

if not selected_items:
    st.warning("No items found.")

else:
    for item in selected_items:

        with st.container(border=True):

            col1, col2 = st.columns([1, 2])

            with col1:
                if item[7] and item[7].strip():
                    st.image(item[7], width=200)

            with col2:
                st.subheader(item[1])
                st.write("Type:", item[8])
                st.write("Category:", item[2])
                st.write("Description:", item[3])
                st.write("Location:", item[4])
                st.write("Date:", item[5])
                st.write("Contact:", item[6])

                st.success("Status: " + item[9])

# AI IMAGE MATCHING
st.divider()
st.header("🤖 AI Image Match Suggestions")

for lost in lost_items:

    matches = []

    for found in found_items:

        if lost[2] == found[2]:

            similarity = calculate_similarity(
                lost[10],
                found[10]
            )

            if similarity >= 35:
                matches.append((found, similarity))

    if matches:

        st.subheader(f"Matches for: {lost[1]}")

        matches.sort(
            key=lambda x: x[1],
            reverse=True
        )

        for found, similarity in matches:

            with st.container(border=True):

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Lost Item**")
                    st.image(lost[7], width=200)
                    st.write(lost[1])

                with col2:
                    st.write("**Found Item**")
                    st.image(found[7], width=200)
                    st.write(found[1])

                st.metric(
                    "Image Similarity",
                    f"{similarity}%"
                )

                st.write("Found at:", found[4])
                st.write("Contact:", found[6])