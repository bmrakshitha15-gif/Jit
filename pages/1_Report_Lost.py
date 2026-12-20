from auth import require_login
require_login()
import streamlit as st
from database import create_table, add_item
from matching import generate_hash
import os
import uuid

st.title("📢 Report Lost Item")

create_table()

os.makedirs("uploads", exist_ok=True)

with st.form("lost_form"):

    item_name = st.text_input("Item Name")

    category = st.selectbox(
        "Category",
        ["Electronics", "ID Card", "Books", "Bag",
         "Keys", "Water Bottle", "Clothing", "Other"]
    )

    description = st.text_area("Description")

    location = st.text_input("Where did you lose the item?")

    date = st.date_input("Date Lost")

    contact = st.text_input("Contact Number or Email")

    image = st.file_uploader(
        "Upload Item Image",
        type=["jpg", "jpeg", "png"]
    )

    submit = st.form_submit_button("Submit Lost Report")

    if submit:

        if not item_name or not location or not contact or not image:
            st.error("Please fill all required fields and upload an image.")

        else:
            file_extension = os.path.splitext(image.name)[1]

            image_path = os.path.join(
                "uploads",
                str(uuid.uuid4()) + file_extension
            )

            with open(image_path, "wb") as file:
                file.write(image.getbuffer())

            image_hash = generate_hash(image_path)

            add_item(
                item_name,
                category,
                description,
                location,
                str(date),
                contact,
                image_path,
                "Lost",
                image_hash
            )

            st.success("Lost item reported successfully!")
            st.image(image_path, width=250)
