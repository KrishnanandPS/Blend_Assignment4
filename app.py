import streamlit as st
import pandas as pd
from main import Sales_insights_assistant

# Page configuration
st.set_page_config(
    page_title="Retail Insights Assistant",
    page_icon="📊",
    layout="wide"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state['messages'] = []
if 'assistant' not in st.session_state:
    st.session_state['assistant'] = None
if 'data_loaded' not in st.session_state:
    st.session_state['data_loaded'] = False

# Title and description
st.title("📊 Retail Insights Assistant")
st.markdown("Ask questions about your sales data and get AI-powered insights")

# Sidebar for file upload and summary
with st.sidebar:
    st.header("📁 Data Upload")
    uploaded_file = st.file_uploader("Upload CSV file", type=['csv'])

    if uploaded_file is not None and not st.session_state['data_loaded']:
        # Save uploaded file temporarily
        with open("temp_sales.csv", "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Initialize assistant
        with st.spinner("Loading data..."):
            st.session_state['assistant'] = Sales_insights_assistant("temp_sales.csv")
            st.session_state['data_loaded'] = True
        st.success("Data loaded successfully!")

    if st.session_state['data_loaded']:
        st.header("📈 Data Overview")
        df = st.session_state['assistant'].df
        st.metric("Total Records", len(df))
        st.metric("Columns", len(df.columns))

        if st.button("Generate Summary Report"):
            with st.spinner("Generating summary..."):
                summary = st.session_state['assistant'].generate_summary_report()
                st.session_state['messages'].append({
                    'role': 'assistant',
                    'content': f"**Summary Report:**\n\n{summary}"
                })

        # Sample questions
        st.header("💡 Example Questions")
        sample_questions = [
            "What is the total sales revenue?",
            "Which region performed best in Q3?",
            "Show top 5 products by sales",
            "What is the average order value?",
            "Compare sales across different categories"
        ]
        for q in sample_questions:
            if st.button(q, key=f"sample_{q}"):
                st.session_state['messages'].append({'role': 'user', 'content': q})
                with st.spinner("Analyzing..."):
                    answer = st.session_state['assistant'].answer_question(q)
                    st.session_state['messages'].append({'role': 'assistant', 'content': answer})

# Main chat interface
if st.session_state['data_loaded']:
    # Display chat history
    for message in st.session_state['messages']:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    # Chat input
    if prompt := st.chat_input("Ask a question about your sales data..."):
        # Add user message
        st.session_state['messages'].append({'role': 'user', 'content': prompt})
        with st.chat_message('user'):
            st.markdown(prompt)

        # Generate response
        with st.chat_message('assistant'):
            with st.spinner("Thinking..."):
                response = st.session_state['assistant'].answer_question(prompt)
                st.markdown(response)
                st.session_state['messages'].append({'role': 'assistant', 'content': response})
else:
    st.info("👈 Please upload a CSV file to get started")

# Footer
st.markdown("---")
