-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: dailyworkdb
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `projects`
--

DROP TABLE IF EXISTS `projects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `projects` (
  `ProjectID` int NOT NULL AUTO_INCREMENT,
  `ProjectDate` date NOT NULL,
  `CompanyID` int NOT NULL,
  `ProjectDescription` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ProjectManagerID` int DEFAULT NULL,
  `StatusID` int DEFAULT NULL,
  `CreatedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`ProjectID`),
  KEY `FK_Projects_Company` (`CompanyID`),
  KEY `FK_Projects_Employee` (`ProjectManagerID`),
  KEY `FK_Projects_Status` (`StatusID`),
  CONSTRAINT `FK_Projects_Company` FOREIGN KEY (`CompanyID`) REFERENCES `companies` (`CompanyID`),
  CONSTRAINT `FK_Projects_Employee` FOREIGN KEY (`ProjectManagerID`) REFERENCES `employees` (`EmployeeID`),
  CONSTRAINT `FK_Projects_Status` FOREIGN KEY (`StatusID`) REFERENCES `status` (`StatusID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `projects`
--

LOCK TABLES `projects` WRITE;
/*!40000 ALTER TABLE `projects` DISABLE KEYS */;
INSERT INTO `projects` VALUES (1,'2024-04-12',4,'FW Implementation, VPN Configuration',NULL,1,'2026-05-12 15:43:00'),(2,'2024-04-15',13,'Configuration the new servers Firwall, WAF',NULL,1,'2026-05-12 15:43:00'),(3,'2024-04-15',14,'Huawei Project (4 VM, WindServer2025 and SQL 2025) + Firewall, WAF and Kaspersky + VPN',NULL,1,'2026-05-12 15:43:00'),(4,'2024-04-23',3,'Sent Scope of work to Marina about upgrade FortiGate firewall',NULL,1,'2026-05-12 15:43:00'),(5,'2024-04-28',4,'Install Active Directory, MS security Baseline and Create users',NULL,1,'2026-05-12 15:43:00'),(6,'2026-05-14',19,'Create tenant and register a new Odoo customer on Huawei cloud Amana Tech.\r\nInternal support of new router and firewall ',NULL,1,'2026-06-07 09:55:23'),(7,'2026-05-12',11,'Working on Nupco from 12 of may, Key points:\r\n- Discussion of new server setup\r\n- Modify the Huawei cloud infrastructure, Networking and backup for the new server\r\n- Implement the server Interface, VIP, node, pool and new policy on F5\r\n- Support related errors before go live like certificate and some contents not loading of the website',NULL,1,'2026-06-07 09:56:01'),(8,'2026-05-17',20,'AI Project',NULL,1,'2026-06-07 10:01:24'),(9,'2026-06-04',13,'Tadkeek (Huawei Cloud Workspace & Consumption):\r\nTadkeek-Workspace configuration (June 4)\r\nTadkeek Workspace (June – recurring follow-ups)\r\nWhat you did:\r\nParticipated in workspace configuration and setup discussions\r\nJoined consumption and billing-related sessions\r\nCoordinated with both internal team and external customer\r\n Summary:\r\nWorked on Huawei Cloud workspace setup, configuration.',NULL,1,'2026-06-30 12:40:53'),(10,'2026-06-22',19,'Create Amanatech odoo server on Huawei',NULL,1,'2026-06-30 12:57:35');
/*!40000 ALTER TABLE `projects` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-08-25 15:51:13
