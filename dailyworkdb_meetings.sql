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
-- Table structure for table `meetings`
--

DROP TABLE IF EXISTS `meetings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `meetings` (
  `MeetingID` int NOT NULL AUTO_INCREMENT,
  `MeetingDate` date NOT NULL,
  `CompanyID` int NOT NULL,
  `MeetingIssue` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `AccountManagerID` int DEFAULT NULL,
  `StatusNotes` varchar(300) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `CreatedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `StatusID` int DEFAULT NULL,
  PRIMARY KEY (`MeetingID`),
  KEY `FK_Meetings_Company` (`CompanyID`),
  KEY `FK_Meetings_Employee` (`AccountManagerID`),
  CONSTRAINT `FK_Meetings_Company` FOREIGN KEY (`CompanyID`) REFERENCES `companies` (`CompanyID`),
  CONSTRAINT `FK_Meetings_Employee` FOREIGN KEY (`AccountManagerID`) REFERENCES `employees` (`EmployeeID`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `meetings`
--

LOCK TABLES `meetings` WRITE;
/*!40000 ALTER TABLE `meetings` DISABLE KEYS */;
INSERT INTO `meetings` VALUES (1,'2024-04-09',15,'Huawei cloud solution and proposal preparation',NULL,'Business Proposal','2026-05-12 15:43:00',NULL),(2,'2024-04-15',7,'SharePoint requirments',NULL,'All details sent to Mona','2026-05-12 15:43:00',NULL),(3,'2024-04-16',8,'FortiGate Device upgrade',NULL,'All details sent to Marina','2026-05-12 15:43:00',NULL),(4,'2024-04-16',14,'some issues',NULL,'requested - done','2026-05-12 15:43:00',NULL),(5,'2024-04-23',13,'Meeting with Huawei To inquire about some points requested by the client.',NULL,'done','2026-05-12 15:43:00',NULL),(6,'2024-04-23',1,'Meeting with Muhsin at Ajoor company, as he was asking about matters related to WAF.',NULL,'done','2026-05-12 15:43:00',NULL),(7,'2024-04-27',12,'MOE Tender',NULL,'Summary - sent to us','2026-05-12 15:43:00',NULL),(8,'2026-05-10',13,'VDI New Solution on Huawei  ',NULL,NULL,'2026-05-12 15:43:00',NULL),(9,'2026-05-05',18,'Technical requirements discussion ',NULL,NULL,'2026-05-12 15:43:00',NULL),(10,'2026-06-25',21,'SAL + Migration from GoDaddy to Microsoft ',NULL,NULL,'2026-06-07 10:07:26',5),(11,'2026-06-15',13,'Tadkeek- consumption discussion (June 15)\r\nSummary: \r\ncost/consumption discussions for Tadkeek.',NULL,NULL,'2026-06-30 12:42:04',1),(12,'2026-06-26',22,'Ensan & RITSOL meeting (June 26)\r\nWhat we did:\r\nAttended multiple coordination sessions with Ensan',NULL,NULL,'2026-06-30 12:44:37',1),(13,'2026-06-24',22,'Ensan & RITSOL (Open Discussion) (June 24)\r\nWhat we did:\r\nDiscussed infrastructure and technical topics',NULL,NULL,'2026-06-30 12:45:12',1),(14,'2026-06-07',22,'RITSOL & Ensan (backup Session) (June 7)\r\nWhat we did \r\nWorked closely with internal team and external stakeholders',NULL,NULL,'2026-06-30 12:46:19',1),(15,'2026-06-14',11,'Nupco (Web Go‑Live & Testing)\r\nMeetings:\r\nNupco Policy Discussion and Web Server Pre‑Live Testing (June 14)\r\nWhat you did:\r\nParticipated in pre-live testing and validation discussions\r\n Summary:\r\nSupported web server readiness and pre-go-live validation activities.',NULL,NULL,'2026-06-30 12:47:00',1),(16,'2026-06-16',23,'PackTech (Billing & Consumption Analysis)\r\nMeetings:\r\nPackTech-Understanding Billing of the Huawei Cloud (June 3)\r\nPackTech consumption discussion (June 16)\r\nWhat you did:\r\nJoined billing understanding session with Huawei\r\nParticipated in consumption analysis discussion\r\n Summary:\r\nWorked on cost analysis and billing understanding for Huawei Cloud resources.',NULL,NULL,'2026-06-30 12:48:58',1),(17,'2026-06-09',24,'Alramzr- GCP requirements (June 9)\r\nWhat you did:\r\nParticipated in requirements gathering sessions\r\nEngaged in RFQ-level discussions\r\n Summary:\r\nContributed to requirements analysis and proposal discussions for Alramz project.',NULL,NULL,'2026-06-30 12:50:34',2),(18,'2026-06-29',24,'Alramz & RFQ Discussions\r\nMeetings:\r\nRFQ | Alramzre (June 29)\r\nWhat you did:\r\nParticipated in requirements gathering sessions\r\nEngaged in RFQ-level discussions',NULL,NULL,'2026-06-30 12:51:14',2),(19,'2026-06-23',26,'Dar Al Majdia Renewal and sizing ',NULL,NULL,'2026-06-30 12:52:45',5),(20,'2026-06-28',27,'ERP Migration to Huawei ',NULL,NULL,'2026-06-30 12:54:19',2),(21,'2026-06-30',25,'Microsoft Exchange Server Upgrade & Migration Project',NULL,NULL,'2026-06-30 12:55:30',5),(22,'2026-06-11',28,'presales - Huawei lead',NULL,NULL,'2026-06-30 13:01:11',3),(23,'2026-06-21',29,'presales - Huawei Lead',NULL,NULL,'2026-06-30 13:01:44',3),(24,'2026-06-25',30,'presales - Huawei Lead',NULL,NULL,'2026-06-30 13:03:34',3),(25,'2026-06-24',31,'Huawei sizing and presales',NULL,NULL,'2026-06-30 13:05:09',2);
/*!40000 ALTER TABLE `meetings` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-08-25 15:51:14
