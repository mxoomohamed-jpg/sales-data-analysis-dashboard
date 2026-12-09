import pandas as pd
import plotly.express as px
import json

# Load sales data
df = pd.read_csv("sales_data.csv")

# Prepare data
df["Date"] = pd.to_datetime(df["Date"])
df["Revenue"] = df["Quantity"] * df["Unit_Price"]
df["Profit"] = df["Quantity"] * (
    df["Unit_Price"] - df["Cost_Price"]
)
df["Month"] = df["Date"].dt.strftime("%Y-%m")

# Convert data to JSON
records = df.to_dict(orient="records")

data_json = json.dumps(
    records,
    default=str
)

# Get filter options
months = sorted(df["Month"].unique().tolist())
products = sorted(df["Product"].unique().tolist())

months_json = json.dumps(months)
products_json = json.dumps(products)

# HTML Dashboard
html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>Sales Analytics Dashboard</title>

    <script src="https://cdn.plot.ly/plotly-3.0.1.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/xlsx/dist/xlsx.full.min.js"></script>

    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            margin: 0;
            padding: 20px;
            color: #1e293b;
        }

        h1 {
            text-align: center;
        }

        .filters, .cards {
            display: grid;
            grid-template-columns:
                repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }

        .filter, .card, .chart {
            background: white;
            padding: 20px;
            border-radius: 12px;
            box-shadow: 0 2px 8px #0001;
        }

        select {
            width: 100%;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #cbd5e1;
            margin-top: 10px;
        }

        .value {
            font-size: 26px;
            font-weight: bold;
        }

        .chart {
            margin: 20px 0;
        }
    </style>
</head>

<body>

<h1>Sales Analytics Dashboard</h1>

<div class="filters">

    <div class="filter">
        <label>Select Month</label>
        <select id="monthFilter">
            <option value="All">All Months</option>
        </select>
    </div>

    <div class="filter">
        <label>Select Product</label>
        <select id="productFilter">
            <option value="All">All Products</option>
        </select>
    </div>

</div>


<div class="filters">
    <button onclick="exportCSV()">Export CSV</button>
    <button onclick="exportExcel()">Export Excel</button>
</div>

<div class="cards">

    <div class="card">
        <h3>Total Revenue</h3>
        <div class="value" id="revenue">0</div>
    </div>

    <div class="card">
        <h3>Total Profit</h3>
        <div class="value" id="profit">0</div>
    </div>

    <div class="card">
        <h3>Profit Margin</h3>
        <div class="value" id="margin">0%</div>
    </div>

    <div class="card">
        <h3>Total Orders</h3>
        <div class="value" id="orders">0</div>
    </div>

</div>

<div class="chart">
    <div id="monthlyChart"></div>
</div>

<div class="chart">
    <div id="productChart"></div>
</div>

<div class="chart">
    <div id="categoryChart"></div>
</div>

<script>
const allData = __DATA_JSON__;

const months = __MONTHS_JSON__;
const products = __PRODUCTS_JSON__;

const monthFilter = document.getElementById("monthFilter");
const productFilter = document.getElementById("productFilter");

months.forEach(month => {
    monthFilter.add(new Option(month, month));
});

products.forEach(product => {
    productFilter.add(new Option(product, product));
});

function updateDashboard() {

    const selectedMonth = monthFilter.value;
    const selectedProduct = productFilter.value;

    const filtered = allData.filter(row => {
        const monthMatch =
            selectedMonth === "All" ||
            row.Month === selectedMonth;

        const productMatch =
            selectedProduct === "All" ||
            row.Product === selectedProduct;

        return monthMatch && productMatch;
    });

    const revenue = filtered.reduce(
        (sum, row) => sum + row.Revenue, 0
    );

    const profit = filtered.reduce(
        (sum, row) => sum + row.Profit, 0
    );

    const margin = revenue > 0
        ? (profit / revenue * 100)
        : 0;

    document.getElementById("revenue").textContent =
        revenue.toLocaleString();

    document.getElementById("profit").textContent =
        profit.toLocaleString();

    document.getElementById("margin").textContent =
        margin.toFixed(2) + "%";

    document.getElementById("orders").textContent =
        filtered.length;

    // Monthly chart
    const monthly = {};

    filtered.forEach(row => {
        monthly[row.Month] =
            (monthly[row.Month] || 0) + row.Revenue;
    });

    Plotly.react("monthlyChart", [{
        x: Object.keys(monthly),
        y: Object.values(monthly),
        type: "bar",
        text: Object.values(monthly).map(
            value => value.toLocaleString()
        ),
        textposition: "auto"
    }], {
        title: "Monthly Revenue",
        xaxis: {title: "Month"},
        yaxis: {title: "Revenue"},
        autosize: true
    }, {responsive: true});

    // Product chart
    const productData = {};

    filtered.forEach(row => {
        productData[row.Product] =
            (productData[row.Product] || 0) + row.Revenue;
    });

    Plotly.react("productChart", [{
        x: Object.keys(productData),
        y: Object.values(productData),
        type: "bar",
        textposition: "auto"
    }], {
        title: "Product Revenue",
        xaxis: {title: "Product"},
        yaxis: {title: "Revenue"},
        autosize: true
    }, {responsive: true});

    // Category chart
    const categoryData = {};

    filtered.forEach(row => {
        categoryData[row.Category] =
            (categoryData[row.Category] || 0) + row.Revenue;
    });

    Plotly.react("categoryChart", [{
        labels: Object.keys(categoryData),
        values: Object.values(categoryData),
        type: "pie",
        hole: 0.4
    }], {
        title: "Revenue by Category",
        autosize: true
    }, {responsive: true});
}


function getFilteredData() {
    const month = monthFilter.value;
    const product = productFilter.value;

    return allData.filter(row =>
        (month === "All" || row.Month === month) &&
        (product === "All" || row.Product === product)
    );
}

function exportCSV() {
    const data = getFilteredData();

    const headers = Object.keys(data[0] || {});
    if (headers.length === 0) {
        alert("No data to export!");
        return;
    }

    const rows = [
        headers.join(","),
        ...data.map(row =>
            headers.map(key =>
                JSON.stringify(row[key] ?? "")
            ).join(",")
        )
    ];

    const blob = new Blob(
        ["\uFEFF" + rows.join(String.fromCharCode(10))],
        {type: "text/csv;charset=utf-8;"}
    );

    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "filtered_sales.csv";
    link.click();
    URL.revokeObjectURL(link.href);
}

function exportExcel() {
    const data = getFilteredData();

    if (data.length === 0) {
        alert("No data to export!");
        return;
    }

    const worksheet = XLSX.utils.json_to_sheet(data);
    const workbook = XLSX.utils.book_new();

    XLSX.utils.book_append_sheet(
        workbook, worksheet, "Sales Data"
    );

    XLSX.writeFile(workbook, "filtered_sales.xlsx");
}

monthFilter.addEventListener("change", updateDashboard);
productFilter.addEventListener("change", updateDashboard);

updateDashboard();
</script>

</body>
</html>
"""

html = html.replace("__DATA_JSON__", data_json)
html = html.replace("__MONTHS_JSON__", months_json)
html = html.replace("__PRODUCTS_JSON__", products_json)

with open("dashboard.html", "w", encoding="utf-8") as file:
    file.write(html)

print("Interactive Dashboard created successfully!")
print("Open http://127.0.0.1:8000/dashboard.html")
