CREATE DATABASE  IF NOT EXISTS `stickerspace` /*!40100 DEFAULT CHARACTER SET utf8mb3 */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `stickerspace`;
-- MySQL dump 10.13  Distrib 8.0.45, for Win64 (x86_64)
--
-- Host: localhost    Database: stickerspace
-- ------------------------------------------------------
-- Server version	8.0.45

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
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',3,'add_permission'),(6,'Can change permission',3,'change_permission'),(7,'Can delete permission',3,'delete_permission'),(8,'Can view permission',3,'view_permission'),(9,'Can add group',2,'add_group'),(10,'Can change group',2,'change_group'),(11,'Can delete group',2,'delete_group'),(12,'Can view group',2,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add block list',7,'add_blocklist'),(26,'Can change block list',7,'change_blocklist'),(27,'Can delete block list',7,'delete_blocklist'),(28,'Can view block list',7,'view_blocklist'),(29,'Can add collection',8,'add_collection'),(30,'Can change collection',8,'change_collection'),(31,'Can delete collection',8,'delete_collection'),(32,'Can view collection',8,'view_collection'),(33,'Can add has sticker',9,'add_hassticker'),(34,'Can change has sticker',9,'change_hassticker'),(35,'Can delete has sticker',9,'delete_hassticker'),(36,'Can view has sticker',9,'view_hassticker'),(37,'Can add leaderboard',10,'add_leaderboard'),(38,'Can change leaderboard',10,'change_leaderboard'),(39,'Can delete leaderboard',10,'delete_leaderboard'),(40,'Can view leaderboard',10,'view_leaderboard'),(41,'Can add sticker',11,'add_sticker'),(42,'Can change sticker',11,'change_sticker'),(43,'Can delete sticker',11,'delete_sticker'),(44,'Can view sticker',11,'view_sticker'),(45,'Can add trade',12,'add_trade'),(46,'Can change trade',12,'change_trade'),(47,'Can delete trade',12,'delete_trade'),(48,'Can view trade',12,'view_trade');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$1200000$MDZp039LaLcFrpbeAPkiHt$3OeJpWugAKMnLe04lbNA3XmvFivh9tZH8BBdXkPQNSA=','2026-07-04 13:33:58.936612',1,'admin','','','admin@gmail.com',1,1,'2026-06-17 13:42:44.698706'),(2,'pbkdf2_sha256$1200000$MChQTqMYuiL24q2dA7zmq2$RytAfQyl5t0fA+E4XhRaVF6GGdviGlA5SW5lDTkCqRg=','2026-06-17 13:44:31.088796',0,'sofija','','','sofija@gmail.com',0,1,'2026-06-17 13:43:05.652385'),(3,'pbkdf2_sha256$1200000$mi028DvTI6gWGfIVT1Dzwu$GMnlVgfQVlF09ZUN0vh+9ks5ZRErQ15+OLuzIWUPkYQ=','2026-07-03 19:57:19.597836',0,'dusica','','','dusica@gmail.com',0,1,'2026-06-17 13:46:45.712622'),(4,'pbkdf2_sha256$1200000$TCyzskysc3XVdP7d5Qd46j$Uk1/5X6g/LM+ytg957siRfJajjyB/wDJxajx9WgA3lM=','2026-07-10 17:25:04.223058',0,'mihajlo','','','mihajlo@gmail.com',0,1,'2026-06-23 20:06:04.583069'),(5,'pbkdf2_sha256$1200000$DS4P0Ay4Ibgu5zg0O3Sqnm$UjLtzCkZYYQmzoo17XYzMItPjb+ATTLJqMVDjVJ6KA8=','2026-06-23 20:07:18.701524',0,'marta','','','marta@gmail.com',0,1,'2026-06-23 20:06:20.077817');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `block_list`
--

DROP TABLE IF EXISTS `block_list`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `block_list` (
  `idBLOCK_LIST` int NOT NULL AUTO_INCREMENT,
  `username` varchar(45) NOT NULL,
  `email` varchar(45) NOT NULL,
  PRIMARY KEY (`idBLOCK_LIST`),
  UNIQUE KEY `email_UNIQUE` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `block_list`
--

LOCK TABLES `block_list` WRITE;
/*!40000 ALTER TABLE `block_list` DISABLE KEYS */;
INSERT INTO `block_list` VALUES (1,'user','user@gmail.com');
/*!40000 ALTER TABLE `block_list` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `collection`
--

DROP TABLE IF EXISTS `collection`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `collection` (
  `idCOLLECTION` int NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `active` tinyint NOT NULL DEFAULT '1',
  PRIMARY KEY (`idCOLLECTION`),
  UNIQUE KEY `name_UNIQUE` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `collection`
--

LOCK TABLES `collection` WRITE;
/*!40000 ALTER TABLE `collection` DISABLE KEYS */;
INSERT INTO `collection` VALUES (1,'Planets',1),(2,'Logo',0);
/*!40000 ALTER TABLE `collection` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(7,'app','blocklist'),(8,'app','collection'),(9,'app','hassticker'),(10,'app','leaderboard'),(11,'app','sticker'),(12,'app','trade'),(2,'auth','group'),(3,'auth','permission'),(4,'auth','user'),(5,'contenttypes','contenttype'),(6,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-06-17 13:42:00.890976'),(2,'auth','0001_initial','2026-06-17 13:42:01.275491'),(3,'admin','0001_initial','2026-06-17 13:42:01.370929'),(4,'admin','0002_logentry_remove_auto_add','2026-06-17 13:42:01.376209'),(5,'admin','0003_logentry_add_action_flag_choices','2026-06-17 13:42:01.381917'),(6,'contenttypes','0002_remove_content_type_name','2026-06-17 13:42:01.486532'),(7,'auth','0002_alter_permission_name_max_length','2026-06-17 13:42:01.529119'),(8,'auth','0003_alter_user_email_max_length','2026-06-17 13:42:01.573381'),(9,'auth','0004_alter_user_username_opts','2026-06-17 13:42:01.578085'),(10,'auth','0005_alter_user_last_login_null','2026-06-17 13:42:01.616410'),(11,'auth','0006_require_contenttypes_0002','2026-06-17 13:42:01.618324'),(12,'auth','0007_alter_validators_add_error_messages','2026-06-17 13:42:01.623050'),(13,'auth','0008_alter_user_username_max_length','2026-06-17 13:42:01.668399'),(14,'auth','0009_alter_user_last_name_max_length','2026-06-17 13:42:01.713367'),(15,'auth','0010_alter_group_name_max_length','2026-06-17 13:42:01.757251'),(16,'auth','0011_update_proxy_permissions','2026-06-17 13:42:01.762226'),(17,'auth','0012_alter_user_first_name_max_length','2026-06-17 13:42:01.805520'),(18,'sessions','0001_initial','2026-06-17 13:42:01.828440'),(19,'app','0001_initial','2026-07-07 16:53:16.880674'),(20,'app','0002_alter_blocklist_options_alter_collection_options_and_more','2026-07-07 17:10:41.909624');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` VALUES ('726wjmrtgfyvlodvnxgamttsdq0ld1ap','.eJxVjEsOwjAMBe-SNYrqNnERS_acobIdmxRQIvWzqrg7VOoCtm9m3uYGWpc8rLNOw5jcxQV3-t2Y5KllB-lB5V691LJMI_td8Qed_a0mfV0P9-8g05y_dUMJqJcGkMFSDGagwEKIHGPboSlDH4ytSdqKhbOIgJIAI3Zs6N4fEIU5ZA:1wiEyG:_6boye6hcylv4WLTfYZiVv61oH_MZ3aFPObxJs3V3bA','2026-07-24 17:25:04.234468'),('jkuv89urnsjem2kx4o729ex1ea0clhuh','.eJxVjEEKwyAQAP-y5yJo1Zgce-8bZN11a9qiEJNT6N9LIIf2OjPMDhG3tcSt5yXODBNouPyyhPTK9RD8xPpoilpdlzmpI1Gn7ereOL9vZ_s3KNgLTGCZghB5z95dMTsTPGozJvQibNkkHmQUK8TBsRkyoUtOoxhxOrN4-HwBF3U5kg:1wZqbt:4YwujH-7q55FgP5VfJugWySyfvFxVNc8t6Nz-4RZjuM','2026-07-01 13:47:17.652383');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `has_sticker`
--

DROP TABLE IF EXISTS `has_sticker`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `has_sticker` (
  `idUSER` int NOT NULL,
  `idSTICKER` int NOT NULL,
  `quantity` int NOT NULL DEFAULT '1',
  KEY `FK_STICKER_HAS_STICKER_idx` (`idSTICKER`),
  KEY `FK_USER_HAS_STICKER_idx` (`idUSER`),
  CONSTRAINT `FK_STICKER_HAS_STICKER` FOREIGN KEY (`idSTICKER`) REFERENCES `sticker` (`idSTICKER`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `FK_USER_HAS_STICKER` FOREIGN KEY (`idUSER`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `has_sticker`
--

LOCK TABLES `has_sticker` WRITE;
/*!40000 ALTER TABLE `has_sticker` DISABLE KEYS */;
INSERT INTO `has_sticker` VALUES (2,1,3),(2,5,5),(3,2,1),(3,5,2),(3,6,1),(4,1,6),(4,8,1),(5,2,2),(5,3,1),(5,4,4),(4,7,1);
/*!40000 ALTER TABLE `has_sticker` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `leaderboard`
--

DROP TABLE IF EXISTS `leaderboard`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `leaderboard` (
  `idLEADERBOARD` int NOT NULL AUTO_INCREMENT,
  `score` int NOT NULL,
  `finished_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `idUSER` int NOT NULL,
  `difficulty` varchar(20) NOT NULL,
  PRIMARY KEY (`idLEADERBOARD`),
  KEY `FK_USER_LEADERBOARD_idx` (`idUSER`),
  CONSTRAINT `FK_USER_LEADERBOARD` FOREIGN KEY (`idUSER`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `leaderboard`
--

LOCK TABLES `leaderboard` WRITE;
/*!40000 ALTER TABLE `leaderboard` DISABLE KEYS */;
INSERT INTO `leaderboard` VALUES (1,1500,'2026-01-25 02:17:30.784672',2,'hard'),(2,1400,'2026-02-12 22:56:30.785599',3,'hard'),(3,1300,'2026-05-20 20:57:30.785924',4,'normal'),(4,1200,'2026-03-18 13:27:30.786266',5,'easy'),(5,1260,'2026-07-10 17:27:10.855653',4,'normal'),(6,760,'2026-07-10 17:29:27.236236',4,'easy'),(7,1770,'2026-07-10 18:01:44.235666',4,'normal'),(8,1450,'2026-07-01 10:15:22.000000',2,'easy'),(9,2380,'2026-07-01 14:32:10.000000',3,'easy'),(10,4125,'2026-07-02 09:05:47.000000',4,'normal'),(11,5670,'2026-07-02 18:41:33.000000',5,'normal'),(12,6895,'2026-07-03 11:28:15.000000',2,'hard'),(13,7210,'2026-07-03 20:54:08.000000',3,'hard'),(14,3540,'2026-07-04 08:12:51.000000',4,'easy'),(15,8765,'2026-07-04 16:39:20.000000',5,'hard'),(16,4935,'2026-07-05 13:47:05.000000',2,'normal'),(17,9320,'2026-07-05 21:10:44.000000',3,'hard'),(18,2785,'2026-07-06 10:03:18.000000',4,'easy'),(19,8150,'2026-07-06 19:26:37.000000',5,'normal'),(20,9995,'2026-07-07 15:44:12.000000',2,'hard'),(21,6375,'2026-07-08 12:17:56.000000',3,'normal'),(22,1860,'2026-07-09 09:31:40.000000',4,'easy'),(23,7540,'2026-07-09 22:08:13.000000',5,'hard'),(24,5280,'2026-07-10 11:55:29.000000',2,'normal'),(25,3410,'2026-07-10 17:42:01.000000',3,'easy'),(26,9050,'2026-07-11 08:14:45.000000',4,'hard'),(27,6625,'2026-07-11 13:50:30.000000',5,'normal');
/*!40000 ALTER TABLE `leaderboard` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sticker`
--

DROP TABLE IF EXISTS `sticker`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sticker` (
  `idSTICKER` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `rarity` varchar(20) NOT NULL,
  `src` varchar(100) NOT NULL,
  `collection` int NOT NULL,
  PRIMARY KEY (`idSTICKER`),
  KEY `FK_COLLECTION_STICKER_idx` (`collection`),
  CONSTRAINT `FK_COLLECTION_STICKER` FOREIGN KEY (`collection`) REFERENCES `collection` (`idCOLLECTION`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sticker`
--

LOCK TABLES `sticker` WRITE;
/*!40000 ALTER TABLE `sticker` DISABLE KEYS */;
INSERT INTO `sticker` VALUES (1,'Earth','common','earth.png',1),(2,'Mars','rare','mars.png',1),(3,'Jupiter','rare','jupiter.png',1),(4,'Uranus','rare','uranus.png',1),(5,'Mercury','rare','mercury.png',1),(6,'Venus','epic','venus.png',1),(7,'Saturn','epic','saturn.png',1),(8,'Neptune','epic','neptune.png',1),(9,'Logo','epic','logo.png',2);
/*!40000 ALTER TABLE `sticker` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `trade`
--

DROP TABLE IF EXISTS `trade`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `trade` (
  `idTRADE` int NOT NULL AUTO_INCREMENT,
  `user_sender` int NOT NULL,
  `user_receiver` int NOT NULL,
  `sticker_sender` int NOT NULL,
  `sticker_receiver` int NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`idTRADE`),
  KEY `FK_USER_SENDER_TRADE_idx` (`user_sender`),
  KEY `FK_USER_RECEIVER_TRADE_idx` (`user_receiver`),
  KEY `FK_STICKER_SENDER_TRADE_idx` (`sticker_sender`),
  KEY `FK_STICKER_RECEIVER_TRADE_idx` (`sticker_receiver`),
  CONSTRAINT `FK_STICKER_RECEIVER_TRADE` FOREIGN KEY (`sticker_receiver`) REFERENCES `sticker` (`idSTICKER`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `FK_STICKER_SENDER_TRADE` FOREIGN KEY (`sticker_sender`) REFERENCES `sticker` (`idSTICKER`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `FK_USER_RECEIVER_TRADE` FOREIGN KEY (`user_receiver`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `FK_USER_SENDER_TRADE` FOREIGN KEY (`user_sender`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `trade`
--

LOCK TABLES `trade` WRITE;
/*!40000 ALTER TABLE `trade` DISABLE KEYS */;
INSERT INTO `trade` VALUES (1,5,2,2,1,'2026-05-20 17:39:06.267370'),(2,3,5,5,3,'2026-05-20 17:43:36.853702'),(3,4,3,1,2,'2026-05-20 17:43:36.854322'),(4,2,4,5,8,'2026-05-20 17:43:36.854584');
/*!40000 ALTER TABLE `trade` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'stickerspace'
--

--
-- Dumping routines for database 'stickerspace'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-12 19:47:46
