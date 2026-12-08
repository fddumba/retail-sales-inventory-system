
from services.import_service import (
    preview_csv_import,
    import_operational_sales,
)
import streamlit as st
import sqlite3
from services.product_service import register_product, list_products
from services.inventory_service import record_opening_stock, record_stock_receipt
from services.sales_service import record_sale
from services.reporting_service import (
    get_dashboard_summary,
    get_low_stock_products,
    get_sales_report,
    get_sales_detail_report,
    get_inventory_report,
)

# Configure the application.
st.set_page_config(
    page_title="Retail Sales & Inventory System",
    page_icon="🛒",
    layout="wide",
)

# Application navigation.
st.sidebar.title("Community General Store")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Products",
        "Sales",
        "Inventory",
        "CSV Import",
        "Reports",
    ],
)

# Display the selected page.

if menu == "Dashboard":

    st.title("Retail Sales & Inventory Dashboard")

    summary = get_dashboard_summary()
    low_stock = get_low_stock_products()

    st.subheader("Business Performance")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Sales Revenue",
            f"${summary['total_revenue_cents'] / 100:,.2f}",
        )

    with col2:
        st.metric(
            "Completed Sales",
            summary["total_sales"],
        )

    with col3:
        st.metric(
            "Units Sold",
            summary["total_units_sold"],
        )

    st.divider()
    st.subheader("Inventory Overview")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric(
            "Active Products",
            summary["total_products"],
        )

    with col5:
        st.metric(
            "Stock Units Available",
            summary["total_stock_units"],
        )

    with col6:
        st.metric(
            "Low-stock Products",
            summary["low_stock_products"],
        )

    st.divider()
    st.subheader("Low-stock Alerts")

    if low_stock:
        st.warning(
            f"{len(low_stock)} product(s) require stock attention."
        )
        st.dataframe(
            low_stock,
            width="stretch",
            hide_index=True,
        )
    else:
        st.success("No products are currently below their reorder thresholds.")

elif menu == "Products":
    st.title("Product Management")

    st.subheader("Register New Product")

    with st.form("product_registration"):
        sku = st.text_input("SKU (Product Code)")
        product_name = st.text_input("Product Name")
        category = st.text_input("Category")
        price = st.number_input(
            "Selling Price",
            min_value=0.0,
            value=0.0,
            step=0.01,
            format="%.2f",
        )
        threshold = st.number_input(
            "Reorder Threshold",
            min_value=0,
            value=5,
            step=1,
        )

        submitted = st.form_submit_button("Register Product")

    if submitted:
        try:
            product_id = register_product(
                sku=sku,
                product_name=product_name,
                selling_price_cents=int(round(price * 100)),
                category=category,
                reorder_threshold=int(threshold),
            )
            st.success(f"Product registered! ID: {product_id}")
        except (ValueError, sqlite3.IntegrityError) as error:
            st.error(str(error))

    st.divider()
    st.subheader("Product Catalog")

    products = list_products()

    if products:
        st.dataframe(
            products,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No products have been registered yet.")



elif menu == "Sales":
    st.title("Sales Management")
    st.subheader("Record Customer Sale")

    products = [
        p for p in list_products()
        if p["is_active"] == 1
    ]

    if not products:
        st.warning("Register an active product before recording sales.")
    else:
        with st.form("sales_form"):
            sale_reference = st.text_input(
                "Sale Reference",
                placeholder="Example: SALE-001",
            )

            st.write("Select products and enter the quantities to sell.")

            quantities = {}

            for product in products:
                product_id = product["product_id"]
                quantity_on_hand = product["quantity_on_hand"]
                price = product["selling_price_cents"] / 100

                quantities[product_id] = st.number_input(
                    (
                        f"{product['product_name']} "
                        f"({product['sku']}) — "
                        f"${price:.2f} each — "
                        f"{quantity_on_hand} available"
                    ),
                    min_value=0,
                    value=0,
                    step=1,
                    key=f"sale_quantity_{product_id}",
                )

            submitted = st.form_submit_button("Record Sale")

        if submitted:
            items = [
                {
                    "product_id": product_id,
                    "quantity": int(quantity),
                }
                for product_id, quantity in quantities.items()
                if quantity > 0
            ]

            try:
                sale_id = record_sale(
                    sale_reference=sale_reference,
                    items=items,
                )
                st.success(f"Sale recorded successfully! ID: {sale_id}")

            except (ValueError, sqlite3.IntegrityError) as error:
                st.error(str(error))

    st.divider()
    st.subheader("Current Stock Balances")

    st.dataframe(
        list_products(),
        width="stretch",
        hide_index=True,
    )



elif menu == "Inventory":
    st.title("Inventory Management")

    products = list_products()

    if not products:
        st.warning("Register products before recording inventory.")

    else:
        product_options = {
            f"{p['product_name']} ({p['sku']})": p["product_id"]
            for p in products
        }

        st.subheader("Record Opening Stock")

        with st.form("opening_stock_form"):
            selected_product = st.selectbox(
                "Product",
                options=list(product_options),
            )

            opening_quantity = st.number_input(
                "Opening Quantity",
                min_value=1,
                value=1,
                step=1,
            )

            opening_submitted = st.form_submit_button(
                "Record Opening Stock"
            )

        if opening_submitted:
            try:
                product_id = product_options[selected_product]

                record_opening_stock(
                    product_id=product_id,
                    quantity=int(opening_quantity),
                )

                st.success("Opening stock recorded successfully!")

            except (ValueError, sqlite3.IntegrityError) as error:
                st.error(str(error))

        st.divider()
        st.subheader("Record Stock Receipt")

        with st.form("stock_receipt_form"):
            receipt_product = st.selectbox(
                "Product",
                options=list(product_options),
            )

            receipt_quantity = st.number_input(
                "Received Quantity",
                min_value=1,
                value=1,
                step=1,
            )

            receipt_note = st.text_input(
                "Receipt Note",
                placeholder="Example: Supplier delivery",
            )

            receipt_submitted = st.form_submit_button(
                "Record Stock Receipt"
            )

        if receipt_submitted:
            try:
                product_id = product_options[receipt_product]

                new_quantity = record_stock_receipt(
                    product_id=product_id,
                    quantity=int(receipt_quantity),
                    note=receipt_note,
                )

                st.success(
                    f"Stock receipt recorded! "
                    f"New stock balance: {new_quantity}"
                )

            except (ValueError, sqlite3.IntegrityError) as error:
                st.error(str(error))

        st.divider()
        st.subheader("Current Inventory")

        st.dataframe(
            list_products(),
            width="stretch",
            hide_index=True,
        )



elif menu == "CSV Import":

    st.title("Sales CSV Import")

    st.write(
        "Upload operational sales transactions, "
        "review validation results, and confirm import."
    )

    uploaded_file = st.file_uploader(
        "Select Sales CSV File",
        type=["csv"],
    )

    if uploaded_file is not None:

        try:
            csv_text = uploaded_file.getvalue().decode("utf-8-sig")

            preview = preview_csv_import(csv_text)

            st.subheader("Import Preview")

            col1, col2 = st.columns(2)

            col1.metric(
                "Valid Transactions",
                preview["valid_count"],
            )

            col2.metric(
                "Rejected Transactions",
                preview["rejected_count"],
            )

            if preview["valid"]:
                st.write("Transactions Ready for Import")

                st.dataframe(
                    [
                        {
                            "Sale Reference": item["sale_reference"],
                            "Date/Time": item["sale_datetime"],
                            "Number of Products": len(item["items"]),
                        }
                        for item in preview["valid"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

            if preview["rejected"]:
                st.warning("Some transactions cannot be imported.")

                st.dataframe(
                    [
                        {
                            "Sale Reference": item["sale_reference"],
                            "Reason": item["reason"],
                        }
                        for item in preview["rejected"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

            st.divider()

            st.warning(
                "Confirming the import will record accepted sales "
                "and deduct inventory quantities."
            )

            confirm = st.checkbox(
                "I have reviewed the transactions and authorize import."
            )

            if st.button(
                "Confirm Sales Import",
                disabled=not confirm or preview["valid_count"] == 0,
            ):

                results = import_operational_sales(
                    csv_text,
                    confirmed=True,
                )

                st.success("Import processing completed.")

                col1, col2, col3 = st.columns(3)

                col1.metric("Accepted", results["accepted_count"])
                col2.metric("Rejected", results["rejected_count"])
                col3.metric("Skipped", results["skipped_count"])

                if results["rejected"]:
                    st.dataframe(results["rejected"])

                if results["skipped"]:
                    st.info("Existing transactions were skipped.")

        except (ValueError, UnicodeError) as error:
            st.error(f"CSV validation error: {error}")



elif menu == "Reports":
    st.title("Operational Reports")

    report = st.selectbox(
        "Select Report",
        [
            "Sales Transactions",
            "Detailed Sales",
            "Current Inventory",
        ],
    )

    if report == "Sales Transactions":
        st.subheader("Sales Transaction Report")

        sales = get_sales_report()

        if sales:
            for sale in sales:
                sale["total_amount"] = (
                    sale["total_amount_cents"] / 100
                )

            st.dataframe(
                [
                    {
                        "Sale Reference": sale["sale_reference"],
                        "Date/Time": sale["sale_datetime"],
                        "Status": sale["status"],
                        "Total ($)": sale["total_amount"],
                    }
                    for sale in sales
                ],
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("No sales transactions recorded.")

    elif report == "Detailed Sales":
        st.subheader("Detailed Sales Report")

        details = get_sales_detail_report()

        if details:
            st.dataframe(
                [
                    {
                        "Sale Reference": item["sale_reference"],
                        "Date/Time": item["sale_datetime"],
                        "Product": item["product_name"],
                        "SKU": item["sku"],
                        "Quantity": item["quantity"],
                        "Unit Price ($)": item["unit_price_cents"] / 100,
                        "Line Total ($)": item["line_total_cents"] / 100,
                    }
                    for item in details
                ],
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("No sales details available.")

    elif report == "Current Inventory":
        st.subheader("Current Inventory Report")

        inventory = get_inventory_report()

        if inventory:
            st.dataframe(
                [
                    {
                        "SKU": item["sku"],
                        "Product": item["product_name"],
                        "Category": item["category"],
                        "Quantity Available": item["quantity_on_hand"],
                        "Reorder Threshold": item["reorder_threshold"],
                        "Stock Status": item["stock_status"],
                    }
                    for item in inventory
                ],
                width="stretch",
                hide_index=True,
            )
        else:
            st.info("No inventory records available.")
