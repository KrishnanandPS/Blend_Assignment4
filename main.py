import os
import pandas as pd
import google.generativeai as genai
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate


class Sales_insights_assistant:
    def __init__(self, csv_path):

       
        self.df = pd.read_csv(csv_path,low_memory=False)

        self.llm = ChatOllama(
            model = "llama3.1",
            temperature = 0.2
        )

        self.agent = create_pandas_dataframe_agent(
            self.llm,
            self.df,
            verbose = True,
            allow_dangerous_code=True,
            agent_type= "tool-calling"
        )

        self.system_prompt = """ 
        You are a Retail Analytics Expert analyzing Amazon sales data.
        
        Dataset Context:
        - Columns: {columns}
        - Total Records: {records}
        - Date Range: {date_range}
        
        Instructions:
        1. Provide specific numbers and metrics in your answers
        2. Always mention the time period for trends
        3. Compare performance across regions/products when relevant
        4. If data is missing, clearly state limitations
        5. Format numbers with proper units (currency, percentages)
        6. Be concise but insightful
        
        Answer the user's question based on the sales data.
        """

    def get_data_summary(self):

        """Generate a comprehensive data summary"""
        summary = {
            'total_records': len(self.df),
            'columns': list(self.df.columns),
            'date_range': f"{self.df['Date'].min()} to {self.df['Date'].max()}" if 'Date' in self.df.columns else 'N/A',
            'numeric_summary': self.df.describe().to_dict(),
            'missing_values': self.df.isnull().sum().to_dict()
        }

        return summary

    def generate_summary_report(self):

        prompt = f"""
         Analyze this sales dataset and provide a concise executive summary covering:
        1. Total sales performance
        2. Top 3 performing products/categories
        3. Best performing region
        4. Key trends or patterns
        5. Notable insights or anomalies    
        
        Dataset shape: {self.df.shape}
        Columns: {list(self.df.columns)}
        Sample data:\n{self.df.head().to_string()}
        
        """


        response = self.llm.invoke(prompt)
        return response.text

    def answer_question(self, question):
        """Answer specific business questions"""
        # Enhance question with context

        try:
            if 'Date' in self.df.columns:
                date_col = pd.to_datetime(self.df['Date'], errors='coerce')
                date_range = f"{date_col.min()} to {date_col.max()}"
            else:
                date_range = 'N/A'
        except:
            date_range = 'N/A'

        enhanced_prompt = self.system_prompt.format(
            columns=", ".join(self.df.columns),
            records=len(self.df),
            date_range=date_range
        ) + f"\n\nQuestion: {question}"

        try:
            response = self.agent.run(enhanced_prompt)
            return response
        except Exception as e:
            return f"Error processing question: {str(e)}"


if __name__ == "__main__":
    assistant = Sales_insights_assistant('Amazon_Sales_Clean.csv')

    print("=== Sales Data Summary Report ===")
    print(assistant.generate_summary_report())

    print("\n=== Interactive Q&A ===")
    while True:
        question = input("\nAsk a question (or 'quit' to exit): ")
        if question.lower() == 'quit':
            break
        answer = assistant.answer_question(question)
        print(f"\nAnswer: {answer}")