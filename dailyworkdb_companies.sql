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
-- Table structure for table `companies`
--

DROP TABLE IF EXISTS `companies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `companies` (
  `CompanyID` int NOT NULL AUTO_INCREMENT,
  `CompanyName` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `Phone` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `Email` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `Address` text COLLATE utf8mb4_unicode_ci,
  `CreatedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`CompanyID`),
  UNIQUE KEY `CompanyName` (`CompanyName`)
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `companies`
--

LOCK TABLES `companies` WRITE;
/*!40000 ALTER TABLE `companies` DISABLE KEYS */;
INSERT INTO `companies` VALUES (1,'Ajoor',NULL,NULL,NULL,'2026-05-12 15:43:00'),(2,'Alfaran Group',NULL,NULL,NULL,'2026-05-12 15:43:00'),(3,'Ali-Qarni',NULL,NULL,NULL,'2026-05-12 15:43:00'),(4,'Aljerasy',NULL,NULL,NULL,'2026-05-12 15:43:00'),(5,'Emdad',NULL,NULL,NULL,'2026-05-12 15:43:00'),(6,'Future Vision',NULL,NULL,NULL,'2026-05-12 15:43:00'),(7,'Karaker',NULL,NULL,NULL,'2026-05-12 15:43:00'),(8,'Metroflow',NULL,NULL,NULL,'2026-05-12 15:43:00'),(9,'Mobicom',NULL,NULL,NULL,'2026-05-12 15:43:00'),(10,'MOE',NULL,NULL,NULL,'2026-05-12 15:43:00'),(11,'Nupco',NULL,NULL,NULL,'2026-05-12 15:43:00'),(12,'STC',NULL,NULL,NULL,'2026-05-12 15:43:00'),(13,'Tadkeek',NULL,NULL,NULL,'2026-05-12 15:43:00'),(14,'Yassor Elmshaaer',NULL,NULL,NULL,'2026-05-12 15:43:00'),(15,'الحل الأمثل',NULL,NULL,NULL,'2026-05-12 15:43:00'),(16,'Accreditation-pioneers-int',NULL,NULL,NULL,'2026-05-12 15:43:00'),(17,'UFM',NULL,NULL,NULL,'2026-05-12 15:43:00'),(18,'Wood World ',NULL,NULL,NULL,'2026-05-12 15:43:00'),(19,'Amana Tech','','','','2026-06-07 09:53:43'),(20,'Ritsol','','','','2026-06-07 10:01:04'),(21,'Archer Investments','','','','2026-06-07 10:06:08'),(22,'Ensan','','','','2026-06-30 12:43:49'),(23,'PackTech','','','','2026-06-30 12:48:06'),(24,'Alramz','','','','2026-06-30 12:49:27'),(25,'Nabil-Elshiek','','','','2026-06-30 12:49:40'),(26,'Dar Al Majidia ','','','','2026-06-30 12:52:16'),(27,'Amanast','','','','2026-06-30 12:53:28'),(28,'سحب لحلول المياه','','','','2026-06-30 12:58:48'),(29,'تربوموف للخدمات اللوجستية','','','','2026-06-30 12:59:01'),(30,'العهد الوطنية لخدمات حجاج الداخل','','','','2026-06-30 12:59:15'),(31,'المياه السعودية','','','','2026-06-30 13:00:06');
/*!40000 ALTER TABLE `companies` ENABLE KEYS */;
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
