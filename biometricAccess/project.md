# Academic Management, IoT Access Control & 2FA Platform

> **Confidentiality Notice:** Source code and full live access are kept private due to institutional security policies and deployment agreements.

An end-to-end cross-platform solution (**Web & Mobile**) designed to automate school administration, integrate real-time **IoT biometric access control**, and enforce in-person classroom attendance through a dynamic **Two-Factor Authentication (2FA)** system.

* ** Database model: **

* ![DB](./assets/DB.png)

* ** Page images : **

* ![1](./assets/1.png)

* ![2](./assets/2.png)

* ![3](./assets/3.png)

* ![4](./assets/4.png) 

* ![5](./assets/5.png)

* ![6](./assets/6.png)

* ![7](./assets/7.png)

* ![8](./assets/8.png) 
---

### 👨‍💻 My Role: Tech Lead & Database Architect
Leading a 10-member development team, I was responsible for the backend architecture, database engineering, and cloud deployment infrastructure:

* **Database Architecture (SQL):** Designed and implemented a normalized relational schema in **MySQL**, handling complex relationships across enrollments, dynamic class sessions, attendance logs, grades, and role-based permissions.
* **Backend & IoT Integration (Python):** Built the Python API endpoints handling incoming HTTP/JSON requests from the **Arduino biometric hardware**, dynamic 2FA validation logic, and core CRUD operations.
* **Infrastructure & DevOps:** Configured containerized development environments with **Docker**, managed version control via **GitHub**, and deployed cloud services on **Railway**.
* **Frontend & Styling:** Contributed to cross-platform views using **React Native Web** and modular styling with **SASS**.

---

### ⚙️ System Architecture & Core Features

```mermaid
flowchart LR
    A[Biometric Fingerprint Sensor - Arduino] -->|HTTP / JSON| B[Python Backend API - Railway]
    B -->|SQL Transaction| C[(MySQL Database)]
    D[React Native Web / Mobile App] <-->|REST API + Dynamic 2FA| B