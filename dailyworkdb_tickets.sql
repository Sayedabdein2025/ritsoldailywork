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
-- Table structure for table `tickets`
--

DROP TABLE IF EXISTS `tickets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tickets` (
  `TicketID` int NOT NULL AUTO_INCREMENT,
  `TicketDate` date NOT NULL,
  `CompanyID` int NOT NULL,
  `TaskDescription` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `AccountManagerID` int DEFAULT NULL,
  `StatusID` int DEFAULT NULL,
  `CreatedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`TicketID`),
  KEY `FK_Tickets_Company` (`CompanyID`),
  KEY `FK_Tickets_Employee` (`AccountManagerID`),
  KEY `FK_Tickets_Status` (`StatusID`),
  CONSTRAINT `FK_Tickets_Company` FOREIGN KEY (`CompanyID`) REFERENCES `companies` (`CompanyID`),
  CONSTRAINT `FK_Tickets_Employee` FOREIGN KEY (`AccountManagerID`) REFERENCES `employees` (`EmployeeID`),
  CONSTRAINT `FK_Tickets_Status` FOREIGN KEY (`StatusID`) REFERENCES `status` (`StatusID`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tickets`
--

LOCK TABLES `tickets` WRITE;
/*!40000 ALTER TABLE `tickets` DISABLE KEYS */;
INSERT INTO `tickets` VALUES (1,'2024-04-09',8,'Install cPanel & Softaculous for Metroflow on server.1 and troubleshoot their VPN.',NULL,1,'2026-05-12 15:43:00'),(2,'2024-04-15',10,'Increase the MOC backup vault and set an alarm rule',NULL,1,'2026-05-12 15:43:00'),(3,'2024-04-16',10,'Update cPanel, Update imunify365 and update AI-Bolit',NULL,1,'2026-05-12 15:43:00'),(4,'2024-04-23',5,'Support the internal customer emdad for cPanel password reset and 2FA.',NULL,1,'2026-05-12 15:43:00'),(5,'2024-04-26',10,'Sizing (down grade) for MOC',NULL,1,'2026-05-12 15:43:00'),(6,'2024-04-27',9,'Problem with cPanel (no spaces)',NULL,1,'2026-05-12 15:43:00'),(7,'2024-04-27',2,'Problem with cPanel (ticket sent to Funo)',NULL,3,'2026-05-12 15:43:00'),(8,'2024-04-27',13,'Collecte date from Huawei to install VDI',NULL,1,'2026-05-12 15:43:00'),(9,'2024-04-27',11,'Some tasks from Amany\r\n',NULL,2,'2026-05-12 15:43:00'),(10,'2026-05-06',13,'The renewal pricing for Tadkeek Company related to Huawei Cloud has been sent.\r\nI performed a one-year sizing, as the renewal was previously done on a monthly basis. However, this time, an annual renewal was requested.\r\nAccordingly, we prepared the pricing for one year and sent it to Marina.\r\n',NULL,5,'2026-05-12 15:43:00'),(11,'2026-05-05',17,'I worked with a company called UFM that was subjected to a cyberattack targeting their Microsoft environment. I managed to contain and resolve the issue, and full operations were successfully restored to normal.\r\n',NULL,1,'2026-05-12 15:43:00'),(12,'2026-05-03',11,'We also worked on optimizing and configuring their network infrastructure in preparation for deploying a new server.\r\n',NULL,1,'2026-05-12 15:43:00'),(13,'2026-05-10',2,'Support of ALfarran cPanel customer.',NULL,1,'2026-06-07 09:52:33'),(14,'2026-06-01',27,'Amnest Group (Reset Azure tenant MFA, after this issue is resolved i will customize his spendings',NULL,1,'2026-06-30 12:56:58'),(15,'2026-06-16',11,'O&M Nupco, upgrade F5 server and create new server for renewal',NULL,1,'2026-06-30 12:58:00'),(16,'2026-06-23',11,'Configure new manual policy for new website on F5 as per documentation shared from Nupco',NULL,1,'2026-06-30 13:02:59');
/*!40000 ALTER TABLE `tickets` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-08-25 15:51:15
