A modern, full-stack web application that intelligently parses PDF resumes to extract key candidate information. The application features a stunning, interactive 3D background and saves all extracted data to a PostgreSQL database.



This project was developed as part of an internship with Codec Technologica.













&nbsp;Key Features=



Intelligent Information Extraction: Extracts Name, Email, Phone Number, Skills, and Education from PDF resumes.



AI-Powered Parsing: Uses the spaCy Natural Language Processing library for accurate entity recognition.



Robust Name Recognition: Implements an advanced, targeted search logic to correctly identify candidate names, avoiding common NLP errors.



Database Storage: All parsed data is securely stored in a PostgreSQL database for persistence.



Stunning User Interface: A modern, single-page application feel with a dynamic, interactive 3D "Halo" effect background built with Three.js and Vanta.js.



Responsive Design: The user interface is fully responsive and works on all screen sizes.







&nbsp;Technologies Used=



Backend: Python, Flask, spaCy, pdfplumber



Database: PostgreSQL, psycopg2



Frontend: HTML, CSS, JavaScript, Bootstrap, Three.js, Vanta.js







&nbsp;How to Set Up and Run the Project=



Prerequisites

Python 3.11 installed on your system.



PostgreSQL server installed and running.









1\. Clone the Repository or Download Source Code

Download the project files to your local machine.



2\. Create and Activate Virtual Environment

Navigate to the project folder (ResumeParser) in your terminal and run the following commands:



\# Create a virtual environment

python -m venv venv



\# Activate the virtual environment

\# On Windows:

.\\venv\\Scripts\\activate

\# On macOS/Linux:

\# source venv/bin/activate



3\. Install Dependencies

Install all the required Python libraries using pip:



pip install Flask psycopg2-binary spacy pdfplumber



4\. Download spaCy Language Model

Download the English language model required by spaCy:



python -m spacy download en\_core\_web\_sm



5\. Set Up the PostgreSQL Database

Open pgAdmin or your preferred PostgreSQL client.



Create a new database and name it resume\_db.



Connect to your new database and run the following SQL query to create the necessary table:



CREATE TABLE candidates (

&nbsp;   id SERIAL PRIMARY KEY,

&nbsp;   name VARCHAR(255),

&nbsp;   email VARCHAR(255),

&nbsp;   phone VARCHAR(50),

&nbsp;   skills TEXT,

&nbsp;   education TEXT,

&nbsp;   uploaded\_on TIMESTAMP DEFAULT CURRENT\_TIMESTAMP

);



6\. Configure the Application

Open the app.py file in a text editor.



Find the DB\_PASS variable and replace "your\_db\_password" with your actual PostgreSQL password.



\# In app.py

DB\_PASS = "password" 



7\. Run the Application

Once the setup is complete, run the Flask web server with the following command:



python app.py



8\. View the Application

The server will start on http://127.0.0.1:5000.



Open this URL in your web browser to see the application live!





















































