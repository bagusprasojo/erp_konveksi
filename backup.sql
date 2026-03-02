-- MySQL dump 10.13  Distrib 8.0.30, for Win64 (x86_64)
--
-- Host: localhost    Database: erp_konveksi
-- ------------------------------------------------------
-- Server version	8.0.30

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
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
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
INSERT INTO `auth_group` VALUES (1,'Admin'),(2,'Admin Gudang'),(4,'Bagian Toko'),(5,'Keuangan'),(6,'Owner'),(3,'Tukang Potong');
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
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
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=145 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add company setting',7,'add_companysetting'),(26,'Can change company setting',7,'change_companysetting'),(27,'Can delete company setting',7,'delete_companysetting'),(28,'Can view company setting',7,'view_companysetting'),(29,'Can add cutting batch',8,'add_cuttingbatch'),(30,'Can change cutting batch',8,'change_cuttingbatch'),(31,'Can delete cutting batch',8,'delete_cuttingbatch'),(32,'Can view cutting batch',8,'view_cuttingbatch'),(33,'Can add fabric item',9,'add_fabricitem'),(34,'Can change fabric item',9,'change_fabricitem'),(35,'Can delete fabric item',9,'delete_fabricitem'),(36,'Can view fabric item',9,'view_fabricitem'),(37,'Can add fabric series',10,'add_fabricseries'),(38,'Can change fabric series',10,'change_fabricseries'),(39,'Can delete fabric series',10,'delete_fabricseries'),(40,'Can view fabric series',10,'view_fabricseries'),(41,'Can add material',11,'add_material'),(42,'Can change material',11,'change_material'),(43,'Can delete material',11,'delete_material'),(44,'Can view material',11,'view_material'),(45,'Can add product',12,'add_product'),(46,'Can change product',12,'change_product'),(47,'Can delete product',12,'delete_product'),(48,'Can view product',12,'view_product'),(49,'Can add sale',13,'add_sale'),(50,'Can change sale',13,'change_sale'),(51,'Can delete sale',13,'delete_sale'),(52,'Can view sale',13,'view_sale'),(53,'Can add supplier',14,'add_supplier'),(54,'Can change supplier',14,'change_supplier'),(55,'Can delete supplier',14,'delete_supplier'),(56,'Can view supplier',14,'view_supplier'),(57,'Can add warehouse',15,'add_warehouse'),(58,'Can change warehouse',15,'change_warehouse'),(59,'Can delete warehouse',15,'delete_warehouse'),(60,'Can view warehouse',15,'view_warehouse'),(61,'Can add closing period',16,'add_closingperiod'),(62,'Can change closing period',16,'change_closingperiod'),(63,'Can delete closing period',16,'delete_closingperiod'),(64,'Can view closing period',16,'view_closingperiod'),(65,'Can add cutting unit',17,'add_cuttingunit'),(66,'Can change cutting unit',17,'change_cuttingunit'),(67,'Can delete cutting unit',17,'delete_cuttingunit'),(68,'Can view cutting unit',17,'view_cuttingunit'),(69,'Can add sale item',18,'add_saleitem'),(70,'Can change sale item',18,'change_saleitem'),(71,'Can delete sale item',18,'delete_saleitem'),(72,'Can view sale item',18,'view_saleitem'),(73,'Can add subcontractor',19,'add_subcontractor'),(74,'Can change subcontractor',19,'change_subcontractor'),(75,'Can delete subcontractor',19,'delete_subcontractor'),(76,'Can view subcontractor',19,'view_subcontractor'),(77,'Can add material movement',20,'add_materialmovement'),(78,'Can change material movement',20,'change_materialmovement'),(79,'Can delete material movement',20,'delete_materialmovement'),(80,'Can view material movement',20,'view_materialmovement'),(81,'Can add finished good',21,'add_finishedgood'),(82,'Can change finished good',21,'change_finishedgood'),(83,'Can delete finished good',21,'delete_finishedgood'),(84,'Can view finished good',21,'view_finishedgood'),(85,'Can add warehouse stock ledger',22,'add_warehousestockledger'),(86,'Can change warehouse stock ledger',22,'change_warehousestockledger'),(87,'Can delete warehouse stock ledger',22,'delete_warehousestockledger'),(88,'Can view warehouse stock ledger',22,'view_warehousestockledger'),(89,'Can add warehouse transfer',23,'add_warehousetransfer'),(90,'Can change warehouse transfer',23,'change_warehousetransfer'),(91,'Can delete warehouse transfer',23,'delete_warehousetransfer'),(92,'Can view warehouse transfer',23,'view_warehousetransfer'),(93,'Can add warehouse transfer item',24,'add_warehousetransferitem'),(94,'Can change warehouse transfer item',24,'change_warehousetransferitem'),(95,'Can delete warehouse transfer item',24,'delete_warehousetransferitem'),(96,'Can view warehouse transfer item',24,'view_warehousetransferitem'),(97,'Can add fabric receipt',25,'add_fabricreceipt'),(98,'Can change fabric receipt',25,'change_fabricreceipt'),(99,'Can delete fabric receipt',25,'delete_fabricreceipt'),(100,'Can view fabric receipt',25,'view_fabricreceipt'),(101,'Can add fabric bundle',26,'add_fabricbundle'),(102,'Can change fabric bundle',26,'change_fabricbundle'),(103,'Can delete fabric bundle',26,'delete_fabricbundle'),(104,'Can view fabric bundle',26,'view_fabricbundle'),(105,'Can add fabric series color',27,'add_fabricseriescolor'),(106,'Can change fabric series color',27,'change_fabricseriescolor'),(107,'Can delete fabric series color',27,'delete_fabricseriescolor'),(108,'Can view fabric series color',27,'view_fabricseriescolor'),(109,'Can add cutting batch fabric',28,'add_cuttingbatchfabric'),(110,'Can change cutting batch fabric',28,'change_cuttingbatchfabric'),(111,'Can delete cutting batch fabric',28,'delete_cuttingbatchfabric'),(112,'Can view cutting batch fabric',28,'view_cuttingbatchfabric'),(113,'Can add finished good receipt',29,'add_finishedgoodreceipt'),(114,'Can change finished good receipt',29,'change_finishedgoodreceipt'),(115,'Can delete finished good receipt',29,'delete_finishedgoodreceipt'),(116,'Can view finished good receipt',29,'view_finishedgoodreceipt'),(117,'Can add finished good receipt item',30,'add_finishedgoodreceiptitem'),(118,'Can change finished good receipt item',30,'change_finishedgoodreceiptitem'),(119,'Can delete finished good receipt item',30,'delete_finishedgoodreceiptitem'),(120,'Can view finished good receipt item',30,'view_finishedgoodreceiptitem'),(121,'Can add product series',31,'add_productseries'),(122,'Can change product series',31,'change_productseries'),(123,'Can delete product series',31,'delete_productseries'),(124,'Can view product series',31,'view_productseries'),(125,'Can add bundle product',32,'add_bundleproduct'),(126,'Can change bundle product',32,'change_bundleproduct'),(127,'Can delete bundle product',32,'delete_bundleproduct'),(128,'Can view bundle product',32,'view_bundleproduct'),(129,'Can add bundle stock',33,'add_bundlestock'),(130,'Can change bundle stock',33,'change_bundlestock'),(131,'Can delete bundle stock',33,'delete_bundlestock'),(132,'Can view bundle stock',33,'view_bundlestock'),(133,'Can add bundling transaction',34,'add_bundlingtransaction'),(134,'Can change bundling transaction',34,'change_bundlingtransaction'),(135,'Can delete bundling transaction',34,'delete_bundlingtransaction'),(136,'Can view bundling transaction',34,'view_bundlingtransaction'),(137,'Can add unbundling transaction',35,'add_unbundlingtransaction'),(138,'Can change unbundling transaction',35,'change_unbundlingtransaction'),(139,'Can delete unbundling transaction',35,'delete_unbundlingtransaction'),(140,'Can view unbundling transaction',35,'view_unbundlingtransaction'),(141,'Can add bundle component',36,'add_bundlecomponent'),(142,'Can change bundle component',36,'change_bundlecomponent'),(143,'Can delete bundle component',36,'delete_bundlecomponent'),(144,'Can view bundle component',36,'view_bundlecomponent');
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
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `first_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$870000$65ow2CkORYQS8kujgES41J$YLQYe3YQ5xj6JK7tqEyRiUZsWFoB38Ftd+CmuWAVK4o=','2026-02-18 08:52:04.904927',0,'admin','','','',1,1,'2026-02-18 08:50:45.064619'),(2,'pbkdf2_sha256$870000$elK9T72cO2ioh6KIkVD0o3$toH3BXKUGa3YZc3eKNwoPBAz6SLSd3tvTMPjs8+XZNQ=',NULL,0,'gudang','','','',1,1,'2026-02-18 08:50:45.956997'),(3,'pbkdf2_sha256$870000$IRLgQlZPQ5ML7eOLmOiLcj$NUVECjRzOJE8mDhAiGbljTLx0yQBbTU6NGh/PwJmDr4=',NULL,0,'cutting','','','',1,1,'2026-02-18 08:50:46.795229'),(4,'pbkdf2_sha256$870000$zbtAS16MoPxmS8E7yDwTBe$oGK9/q0/rx2ksW2hZAyeh5/DBHiJ3pPGM1Fl/BiMEp8=',NULL,0,'toko','','','',1,1,'2026-02-18 08:50:47.645674'),(5,'pbkdf2_sha256$870000$ChBKUnEPNb3LHBN1zuY5pV$ZY3lg8U5xupf8NFj4RG41FPr83hQWPbQ0yQ8pYxkEfA=',NULL,0,'finance','','','',1,1,'2026-02-18 08:50:48.506693'),(6,'pbkdf2_sha256$870000$FAK4VeP4FwbITyQ3JNJ9yk$BebUl26kRja7QC1RWlQpdWEIL9dHwTHPKJ39p1m5xVY=',NULL,0,'owner','','','',1,1,'2026-02-18 08:50:49.348560');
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
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
INSERT INTO `auth_user_groups` VALUES (1,1,1),(2,2,2),(3,3,3),(4,4,4),(5,5,5),(6,6,6);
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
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
  `object_id` longtext COLLATE utf8mb4_unicode_ci,
  `object_repr` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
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
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(4,'auth','user'),(5,'contenttypes','contenttype'),(36,'erp','bundlecomponent'),(32,'erp','bundleproduct'),(33,'erp','bundlestock'),(34,'erp','bundlingtransaction'),(16,'erp','closingperiod'),(7,'erp','companysetting'),(8,'erp','cuttingbatch'),(28,'erp','cuttingbatchfabric'),(17,'erp','cuttingunit'),(26,'erp','fabricbundle'),(9,'erp','fabricitem'),(25,'erp','fabricreceipt'),(10,'erp','fabricseries'),(27,'erp','fabricseriescolor'),(21,'erp','finishedgood'),(29,'erp','finishedgoodreceipt'),(30,'erp','finishedgoodreceiptitem'),(11,'erp','material'),(20,'erp','materialmovement'),(12,'erp','product'),(31,'erp','productseries'),(13,'erp','sale'),(18,'erp','saleitem'),(19,'erp','subcontractor'),(14,'erp','supplier'),(35,'erp','unbundlingtransaction'),(15,'erp','warehouse'),(22,'erp','warehousestockledger'),(23,'erp','warehousetransfer'),(24,'erp','warehousetransferitem'),(6,'sessions','session');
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
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=31 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-02-18 08:49:39.520642'),(2,'auth','0001_initial','2026-02-18 08:49:39.999381'),(3,'admin','0001_initial','2026-02-18 08:49:40.108333'),(4,'admin','0002_logentry_remove_auto_add','2026-02-18 08:49:40.120329'),(5,'admin','0003_logentry_add_action_flag_choices','2026-02-18 08:49:40.127608'),(6,'contenttypes','0002_remove_content_type_name','2026-02-18 08:49:40.254567'),(7,'auth','0002_alter_permission_name_max_length','2026-02-18 08:49:40.321778'),(8,'auth','0003_alter_user_email_max_length','2026-02-18 08:49:40.358432'),(9,'auth','0004_alter_user_username_opts','2026-02-18 08:49:40.370422'),(10,'auth','0005_alter_user_last_login_null','2026-02-18 08:49:40.419099'),(11,'auth','0006_require_contenttypes_0002','2026-02-18 08:49:40.421942'),(12,'auth','0007_alter_validators_add_error_messages','2026-02-18 08:49:40.435956'),(13,'auth','0008_alter_user_username_max_length','2026-02-18 08:49:40.496590'),(14,'auth','0009_alter_user_last_name_max_length','2026-02-18 08:49:40.556462'),(15,'auth','0010_alter_group_name_max_length','2026-02-18 08:49:40.582176'),(16,'auth','0011_update_proxy_permissions','2026-02-18 08:49:40.592349'),(17,'auth','0012_alter_user_first_name_max_length','2026-02-18 08:49:40.643742'),(18,'erp','0001_initial','2026-02-18 08:49:41.834670'),(19,'erp','0002_fabricbundle_remove_fabricitem_series_and_more','2026-02-18 08:49:42.289735'),(20,'erp','0003_fabricseriescolor','2026-02-18 08:49:42.367258'),(21,'erp','0004_remove_fabricseries_purchase_date','2026-02-18 08:49:42.400568'),(22,'erp','0005_remove_cuttingbatch_fabric_item_and_more','2026-02-18 08:49:42.678670'),(23,'erp','0006_cuttingunit_qty_cuttingunit_qty_remaining_and_more','2026-02-18 08:49:42.952080'),(24,'erp','0007_warehousetransfer_note','2026-02-18 08:49:42.986611'),(25,'erp','0008_cuttingunit_qty_defect','2026-02-18 08:49:43.069743'),(26,'erp','0009_finishedgoodreceipt','2026-02-18 08:49:43.301078'),(27,'erp','0010_remove_finishedgoodreceipt_cutting_unit_and_more','2026-02-18 08:49:43.721322'),(28,'erp','0011_productseries_product_color_product_series','2026-02-18 08:49:43.879495'),(29,'erp','0012_alter_finishedgood_cutting_unit_and_more','2026-02-18 08:49:44.689365'),(30,'sessions','0001_initial','2026-02-18 08:49:44.722959');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `session_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_bundlecomponent`
--

DROP TABLE IF EXISTS `erp_bundlecomponent`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_bundlecomponent` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `qty` int unsigned NOT NULL,
  `product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `erp_bundlecomponent_bundle_product_id_product_id_ab5a9e1e_uniq` (`bundle_product_id`,`product_id`),
  KEY `erp_bundlecomponent_product_id_97ff174f_fk_erp_product_id` (`product_id`),
  CONSTRAINT `erp_bundlecomponent_bundle_product_id_01105e27_fk_erp_bundl` FOREIGN KEY (`bundle_product_id`) REFERENCES `erp_bundleproduct` (`id`),
  CONSTRAINT `erp_bundlecomponent_product_id_97ff174f_fk_erp_product_id` FOREIGN KEY (`product_id`) REFERENCES `erp_product` (`id`),
  CONSTRAINT `erp_bundlecomponent_chk_1` CHECK ((`qty` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_bundlecomponent`
--

LOCK TABLES `erp_bundlecomponent` WRITE;
/*!40000 ALTER TABLE `erp_bundlecomponent` DISABLE KEYS */;
INSERT INTO `erp_bundlecomponent` VALUES ('a7003f0e2bd644d68a064a12c9f2f7c5','2026-02-18 08:50:50.280131','2026-02-18 08:50:50.280131',5,'4842b7b8e5084e9a8a759bff9ff412f2','8e4ea42bdf2a4ea7ba15510a74902cbd');
/*!40000 ALTER TABLE `erp_bundlecomponent` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_bundleproduct`
--

DROP TABLE IF EXISTS `erp_bundleproduct`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_bundleproduct` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `selling_price` decimal(12,2) NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `series_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `erp_bundleproduct_series_id_128bf7af_fk_erp_productseries_id` (`series_id`),
  CONSTRAINT `erp_bundleproduct_series_id_128bf7af_fk_erp_productseries_id` FOREIGN KEY (`series_id`) REFERENCES `erp_productseries` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_bundleproduct`
--

LOCK TABLES `erp_bundleproduct` WRITE;
/*!40000 ALTER TABLE `erp_bundleproduct` DISABLE KEYS */;
INSERT INTO `erp_bundleproduct` VALUES ('8e4ea42bdf2a4ea7ba15510a74902cbd','2026-02-18 08:50:50.270497','2026-02-18 08:50:50.271491','BND-001','Seri Kaos Polos M',375000.00,'','c0ad111db2f245869eb730b20766d724');
/*!40000 ALTER TABLE `erp_bundleproduct` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_bundlestock`
--

DROP TABLE IF EXISTS `erp_bundlestock`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_bundlestock` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `total_cost` decimal(12,2) NOT NULL,
  `qty` int unsigned NOT NULL,
  `qty_remaining` int unsigned NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_bundlestock_bundle_product_id_40b35c9e_fk_erp_bundl` (`bundle_product_id`),
  KEY `erp_bundlestock_warehouse_id_87108b08_fk_erp_warehouse_id` (`warehouse_id`),
  CONSTRAINT `erp_bundlestock_bundle_product_id_40b35c9e_fk_erp_bundl` FOREIGN KEY (`bundle_product_id`) REFERENCES `erp_bundleproduct` (`id`),
  CONSTRAINT `erp_bundlestock_warehouse_id_87108b08_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_bundlestock_chk_1` CHECK ((`qty` >= 0)),
  CONSTRAINT `erp_bundlestock_chk_2` CHECK ((`qty_remaining` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_bundlestock`
--

LOCK TABLES `erp_bundlestock` WRITE;
/*!40000 ALTER TABLE `erp_bundlestock` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_bundlestock` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_bundlingtransaction`
--

DROP TABLE IF EXISTS `erp_bundlingtransaction`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_bundlingtransaction` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `bundle_qty` int unsigned NOT NULL,
  `transaction_date` date NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_stock_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_bundlingtransact_bundle_product_id_d77058bb_fk_erp_bundl` (`bundle_product_id`),
  KEY `erp_bundlingtransact_bundle_stock_id_f519295f_fk_erp_bundl` (`bundle_stock_id`),
  KEY `erp_bundlingtransact_warehouse_id_152ecf17_fk_erp_wareh` (`warehouse_id`),
  CONSTRAINT `erp_bundlingtransact_bundle_product_id_d77058bb_fk_erp_bundl` FOREIGN KEY (`bundle_product_id`) REFERENCES `erp_bundleproduct` (`id`),
  CONSTRAINT `erp_bundlingtransact_bundle_stock_id_f519295f_fk_erp_bundl` FOREIGN KEY (`bundle_stock_id`) REFERENCES `erp_bundlestock` (`id`),
  CONSTRAINT `erp_bundlingtransact_warehouse_id_152ecf17_fk_erp_wareh` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_bundlingtransaction_chk_1` CHECK ((`bundle_qty` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_bundlingtransaction`
--

LOCK TABLES `erp_bundlingtransaction` WRITE;
/*!40000 ALTER TABLE `erp_bundlingtransaction` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_bundlingtransaction` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_closingperiod`
--

DROP TABLE IF EXISTS `erp_closingperiod`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_closingperiod` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `year` int unsigned NOT NULL,
  `month` int unsigned NOT NULL,
  `inventory_method` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `total_material_cost` decimal(12,2) NOT NULL,
  `total_units` int unsigned NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `erp_closingperiod_year_month_bb177c93_uniq` (`year`,`month`),
  CONSTRAINT `erp_closingperiod_chk_1` CHECK ((`year` >= 0)),
  CONSTRAINT `erp_closingperiod_chk_2` CHECK ((`month` >= 0)),
  CONSTRAINT `erp_closingperiod_chk_3` CHECK ((`total_units` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_closingperiod`
--

LOCK TABLES `erp_closingperiod` WRITE;
/*!40000 ALTER TABLE `erp_closingperiod` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_closingperiod` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_companysetting`
--

DROP TABLE IF EXISTS `erp_companysetting`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_companysetting` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `inventory_method` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_companysetting`
--

LOCK TABLES `erp_companysetting` WRITE;
/*!40000 ALTER TABLE `erp_companysetting` DISABLE KEYS */;
INSERT INTO `erp_companysetting` VALUES (1,'FIFO');
/*!40000 ALTER TABLE `erp_companysetting` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_cuttingbatch`
--

DROP TABLE IF EXISTS `erp_cuttingbatch`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_cuttingbatch` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `cut_date` date NOT NULL,
  `result_qty` int unsigned NOT NULL,
  `cutting_cost_per_pcs` decimal(12,2) NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `wip_warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_cuttingbatch_product_id_34d60d01_fk_erp_product_id` (`product_id`),
  KEY `erp_cuttingbatch_wip_warehouse_id_30aa93ad_fk_erp_warehouse_id` (`wip_warehouse_id`),
  CONSTRAINT `erp_cuttingbatch_product_id_34d60d01_fk_erp_product_id` FOREIGN KEY (`product_id`) REFERENCES `erp_product` (`id`),
  CONSTRAINT `erp_cuttingbatch_wip_warehouse_id_30aa93ad_fk_erp_warehouse_id` FOREIGN KEY (`wip_warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_cuttingbatch_chk_1` CHECK ((`result_qty` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_cuttingbatch`
--

LOCK TABLES `erp_cuttingbatch` WRITE;
/*!40000 ALTER TABLE `erp_cuttingbatch` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_cuttingbatch` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_cuttingbatchfabric`
--

DROP TABLE IF EXISTS `erp_cuttingbatchfabric`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_cuttingbatchfabric` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `used_length_m` decimal(12,2) NOT NULL,
  `batch_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fabric_item_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `erp_cuttingbatchfabric_batch_id_fabric_item_id_8d12c5f6_uniq` (`batch_id`,`fabric_item_id`),
  KEY `erp_cuttingbatchfabr_fabric_item_id_dfc9a7a2_fk_erp_fabri` (`fabric_item_id`),
  CONSTRAINT `erp_cuttingbatchfabr_fabric_item_id_dfc9a7a2_fk_erp_fabri` FOREIGN KEY (`fabric_item_id`) REFERENCES `erp_fabricitem` (`id`),
  CONSTRAINT `erp_cuttingbatchfabric_batch_id_2714ccd4_fk_erp_cuttingbatch_id` FOREIGN KEY (`batch_id`) REFERENCES `erp_cuttingbatch` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_cuttingbatchfabric`
--

LOCK TABLES `erp_cuttingbatchfabric` WRITE;
/*!40000 ALTER TABLE `erp_cuttingbatchfabric` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_cuttingbatchfabric` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_cuttingunit`
--

DROP TABLE IF EXISTS `erp_cuttingunit`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_cuttingunit` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `cost_initial` decimal(12,2) NOT NULL,
  `status` varchar(12) COLLATE utf8mb4_unicode_ci NOT NULL,
  `batch_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int unsigned NOT NULL,
  `qty_remaining` int unsigned NOT NULL,
  `qty_defect` int unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_cuttingunit_batch_id_9f8c20df_fk_erp_cuttingbatch_id` (`batch_id`),
  KEY `erp_cuttingunit_product_id_7c4ddc1e_fk_erp_product_id` (`product_id`),
  KEY `erp_cuttingunit_warehouse_id_3b0c8eca_fk_erp_warehouse_id` (`warehouse_id`),
  CONSTRAINT `erp_cuttingunit_batch_id_9f8c20df_fk_erp_cuttingbatch_id` FOREIGN KEY (`batch_id`) REFERENCES `erp_cuttingbatch` (`id`),
  CONSTRAINT `erp_cuttingunit_product_id_7c4ddc1e_fk_erp_product_id` FOREIGN KEY (`product_id`) REFERENCES `erp_product` (`id`),
  CONSTRAINT `erp_cuttingunit_warehouse_id_3b0c8eca_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_cuttingunit_chk_1` CHECK ((`qty` >= 0)),
  CONSTRAINT `erp_cuttingunit_chk_2` CHECK ((`qty_remaining` >= 0)),
  CONSTRAINT `erp_cuttingunit_chk_3` CHECK ((`qty_defect` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_cuttingunit`
--

LOCK TABLES `erp_cuttingunit` WRITE;
/*!40000 ALTER TABLE `erp_cuttingunit` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_cuttingunit` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_fabricbundle`
--

DROP TABLE IF EXISTS `erp_fabricbundle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_fabricbundle` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `receipt_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `erp_fabricbundle_receipt_id_code_18b4f5f1_uniq` (`receipt_id`,`code`),
  CONSTRAINT `erp_fabricbundle_receipt_id_e92eaf2f_fk_erp_fabricreceipt_id` FOREIGN KEY (`receipt_id`) REFERENCES `erp_fabricreceipt` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_fabricbundle`
--

LOCK TABLES `erp_fabricbundle` WRITE;
/*!40000 ALTER TABLE `erp_fabricbundle` DISABLE KEYS */;
INSERT INTO `erp_fabricbundle` VALUES ('e649157287b1468299351c98c529e0c0','2026-02-18 08:50:50.242758','2026-02-18 08:50:50.242758','BUNDLE-001','','5413e9d553ea4b13a6a790b875b6cb5a');
/*!40000 ALTER TABLE `erp_fabricbundle` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_fabricitem`
--

DROP TABLE IF EXISTS `erp_fabricitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_fabricitem` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `color` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `length_initial_m` decimal(12,2) NOT NULL,
  `length_remaining_m` decimal(12,2) NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `purchase_price_per_meter` decimal(12,2) NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_fabricitem_warehouse_id_f8f7ad34_fk_erp_warehouse_id` (`warehouse_id`),
  KEY `erp_fabricitem_bundle_id_e795e09e_fk_erp_fabricbundle_id` (`bundle_id`),
  CONSTRAINT `erp_fabricitem_bundle_id_e795e09e_fk_erp_fabricbundle_id` FOREIGN KEY (`bundle_id`) REFERENCES `erp_fabricbundle` (`id`),
  CONSTRAINT `erp_fabricitem_warehouse_id_f8f7ad34_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_fabricitem`
--

LOCK TABLES `erp_fabricitem` WRITE;
/*!40000 ALTER TABLE `erp_fabricitem` DISABLE KEYS */;
INSERT INTO `erp_fabricitem` VALUES ('33a959fb42f84ff8ab6a78396e1ad8bc','2026-02-18 08:50:50.250761','2026-02-18 08:50:50.251760','Biru',100.00,100.00,'UTUH',25000.00,'','effcbbd768c64b1999fa66420ff7c3f3','e649157287b1468299351c98c529e0c0');
/*!40000 ALTER TABLE `erp_fabricitem` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_fabricreceipt`
--

DROP TABLE IF EXISTS `erp_fabricreceipt`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_fabricreceipt` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `receipt_date` date NOT NULL,
  `price_per_meter` decimal(12,2) NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `series_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `supplier_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_fabricreceipt_series_id_71079a50_fk_erp_fabricseries_id` (`series_id`),
  KEY `erp_fabricreceipt_supplier_id_e0812916_fk_erp_supplier_id` (`supplier_id`),
  KEY `erp_fabricreceipt_warehouse_id_126b66a1_fk_erp_warehouse_id` (`warehouse_id`),
  CONSTRAINT `erp_fabricreceipt_series_id_71079a50_fk_erp_fabricseries_id` FOREIGN KEY (`series_id`) REFERENCES `erp_fabricseries` (`id`),
  CONSTRAINT `erp_fabricreceipt_supplier_id_e0812916_fk_erp_supplier_id` FOREIGN KEY (`supplier_id`) REFERENCES `erp_supplier` (`id`),
  CONSTRAINT `erp_fabricreceipt_warehouse_id_126b66a1_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_fabricreceipt`
--

LOCK TABLES `erp_fabricreceipt` WRITE;
/*!40000 ALTER TABLE `erp_fabricreceipt` DISABLE KEYS */;
INSERT INTO `erp_fabricreceipt` VALUES ('5413e9d553ea4b13a6a790b875b6cb5a','2026-02-18 08:50:50.237755','2026-02-18 08:50:50.238760','2026-02-07',25000.00,'','37e5600339a548de9bba616d5c5b694d','1be821df35034535ac37aad290c85157','effcbbd768c64b1999fa66420ff7c3f3');
/*!40000 ALTER TABLE `erp_fabricreceipt` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_fabricseries`
--

DROP TABLE IF EXISTS `erp_fabricseries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_fabricseries` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `motif` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `supplier_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `erp_fabricseries_supplier_id_d2e4454a_fk_erp_supplier_id` (`supplier_id`),
  CONSTRAINT `erp_fabricseries_supplier_id_d2e4454a_fk_erp_supplier_id` FOREIGN KEY (`supplier_id`) REFERENCES `erp_supplier` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_fabricseries`
--

LOCK TABLES `erp_fabricseries` WRITE;
/*!40000 ALTER TABLE `erp_fabricseries` DISABLE KEYS */;
INSERT INTO `erp_fabricseries` VALUES ('37e5600339a548de9bba616d5c5b694d','2026-02-18 08:50:50.230015','2026-02-18 08:50:50.230015','SER-001','Polos','','1be821df35034535ac37aad290c85157');
/*!40000 ALTER TABLE `erp_fabricseries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_fabricseriescolor`
--

DROP TABLE IF EXISTS `erp_fabricseriescolor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_fabricseriescolor` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `series_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `erp_fabricseriescolor_series_id_name_075a7fa8_uniq` (`series_id`,`name`),
  CONSTRAINT `erp_fabricseriescolor_series_id_d5eb1e9a_fk_erp_fabricseries_id` FOREIGN KEY (`series_id`) REFERENCES `erp_fabricseries` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_fabricseriescolor`
--

LOCK TABLES `erp_fabricseriescolor` WRITE;
/*!40000 ALTER TABLE `erp_fabricseriescolor` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_fabricseriescolor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_finishedgood`
--

DROP TABLE IF EXISTS `erp_finishedgood`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_finishedgood` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `total_cost` decimal(12,2) NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `cutting_unit_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `product_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` int unsigned NOT NULL,
  `qty_remaining` int unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_finishedgood_product_id_1f787c8f_fk_erp_product_id` (`product_id`),
  KEY `erp_finishedgood_warehouse_id_5da77328_fk_erp_warehouse_id` (`warehouse_id`),
  KEY `erp_finishedgood_cutting_unit_id_2323fc5e` (`cutting_unit_id`),
  CONSTRAINT `erp_finishedgood_cutting_unit_id_2323fc5e_fk_erp_cuttingunit_id` FOREIGN KEY (`cutting_unit_id`) REFERENCES `erp_cuttingunit` (`id`),
  CONSTRAINT `erp_finishedgood_product_id_1f787c8f_fk_erp_product_id` FOREIGN KEY (`product_id`) REFERENCES `erp_product` (`id`),
  CONSTRAINT `erp_finishedgood_warehouse_id_5da77328_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_finishedgood_chk_1` CHECK ((`qty` >= 0)),
  CONSTRAINT `erp_finishedgood_chk_2` CHECK ((`qty_remaining` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_finishedgood`
--

LOCK TABLES `erp_finishedgood` WRITE;
/*!40000 ALTER TABLE `erp_finishedgood` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_finishedgood` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_finishedgoodreceipt`
--

DROP TABLE IF EXISTS `erp_finishedgoodreceipt`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_finishedgoodreceipt` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `received_date` date NOT NULL,
  `sewing_cost_per_pcs` decimal(12,2) NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `fg_warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `subcontractor_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_finishedgoodrece_fg_warehouse_id_39208cc0_fk_erp_wareh` (`fg_warehouse_id`),
  KEY `erp_finishedgoodrece_subcontractor_id_464e9e4e_fk_erp_subco` (`subcontractor_id`),
  CONSTRAINT `erp_finishedgoodrece_fg_warehouse_id_39208cc0_fk_erp_wareh` FOREIGN KEY (`fg_warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_finishedgoodrece_subcontractor_id_464e9e4e_fk_erp_subco` FOREIGN KEY (`subcontractor_id`) REFERENCES `erp_subcontractor` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_finishedgoodreceipt`
--

LOCK TABLES `erp_finishedgoodreceipt` WRITE;
/*!40000 ALTER TABLE `erp_finishedgoodreceipt` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_finishedgoodreceipt` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_finishedgoodreceiptitem`
--

DROP TABLE IF EXISTS `erp_finishedgoodreceiptitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_finishedgoodreceiptitem` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `qty_good` int unsigned NOT NULL,
  `qty_defect` int unsigned NOT NULL,
  `cutting_unit_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `finished_good_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `receipt_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_finishedgoodrece_cutting_unit_id_f9aae970_fk_erp_cutti` (`cutting_unit_id`),
  KEY `erp_finishedgoodrece_finished_good_id_681a4368_fk_erp_finis` (`finished_good_id`),
  KEY `erp_finishedgoodrece_receipt_id_baf494b6_fk_erp_finis` (`receipt_id`),
  CONSTRAINT `erp_finishedgoodrece_cutting_unit_id_f9aae970_fk_erp_cutti` FOREIGN KEY (`cutting_unit_id`) REFERENCES `erp_cuttingunit` (`id`),
  CONSTRAINT `erp_finishedgoodrece_finished_good_id_681a4368_fk_erp_finis` FOREIGN KEY (`finished_good_id`) REFERENCES `erp_finishedgood` (`id`),
  CONSTRAINT `erp_finishedgoodrece_receipt_id_baf494b6_fk_erp_finis` FOREIGN KEY (`receipt_id`) REFERENCES `erp_finishedgoodreceipt` (`id`),
  CONSTRAINT `erp_finishedgoodreceiptitem_chk_1` CHECK ((`qty_good` >= 0)),
  CONSTRAINT `erp_finishedgoodreceiptitem_chk_2` CHECK ((`qty_defect` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_finishedgoodreceiptitem`
--

LOCK TABLES `erp_finishedgoodreceiptitem` WRITE;
/*!40000 ALTER TABLE `erp_finishedgoodreceiptitem` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_finishedgoodreceiptitem` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_material`
--

DROP TABLE IF EXISTS `erp_material`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_material` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `unit` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` decimal(12,2) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_material`
--

LOCK TABLES `erp_material` WRITE;
/*!40000 ALTER TABLE `erp_material` DISABLE KEYS */;
INSERT INTO `erp_material` VALUES ('c036a92f1d9e4eb4bf3ae8a96ae30e83','2026-02-18 08:50:50.284103','2026-02-18 08:50:50.284103','Benang','roll',15000.00);
/*!40000 ALTER TABLE `erp_material` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_materialmovement`
--

DROP TABLE IF EXISTS `erp_materialmovement`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_materialmovement` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `movement_type` varchar(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` decimal(12,2) NOT NULL,
  `unit_cost` decimal(12,2) NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `material_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_materialmovement_material_id_ebcb1304_fk_erp_material_id` (`material_id`),
  KEY `erp_materialmovement_warehouse_id_71131c5e_fk_erp_warehouse_id` (`warehouse_id`),
  CONSTRAINT `erp_materialmovement_material_id_ebcb1304_fk_erp_material_id` FOREIGN KEY (`material_id`) REFERENCES `erp_material` (`id`),
  CONSTRAINT `erp_materialmovement_warehouse_id_71131c5e_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_materialmovement`
--

LOCK TABLES `erp_materialmovement` WRITE;
/*!40000 ALTER TABLE `erp_materialmovement` DISABLE KEYS */;
INSERT INTO `erp_materialmovement` VALUES ('49512210d90840df9d0e6516bef3dd51','2026-02-18 08:50:50.288992','2026-02-18 08:50:50.289877','IN',20.00,15000.00,'Seed material','c036a92f1d9e4eb4bf3ae8a96ae30e83','effcbbd768c64b1999fa66420ff7c3f3');
/*!40000 ALTER TABLE `erp_materialmovement` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_product`
--

DROP TABLE IF EXISTS `erp_product`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_product` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `selling_price` decimal(12,2) NOT NULL,
  `color` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `series_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `erp_product_series_id_3e27f2f0_fk_erp_productseries_id` (`series_id`),
  CONSTRAINT `erp_product_series_id_3e27f2f0_fk_erp_productseries_id` FOREIGN KEY (`series_id`) REFERENCES `erp_productseries` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_product`
--

LOCK TABLES `erp_product` WRITE;
/*!40000 ALTER TABLE `erp_product` DISABLE KEYS */;
INSERT INTO `erp_product` VALUES ('4842b7b8e5084e9a8a759bff9ff412f2','2026-02-18 08:50:50.264490','2026-02-18 08:50:50.264490','PRD-001','Kaos Polos',75000.00,'Merah','c0ad111db2f245869eb730b20766d724');
/*!40000 ALTER TABLE `erp_product` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_productseries`
--

DROP TABLE IF EXISTS `erp_productseries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_productseries` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `code` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `size` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL,
  `motif` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_productseries`
--

LOCK TABLES `erp_productseries` WRITE;
/*!40000 ALTER TABLE `erp_productseries` DISABLE KEYS */;
INSERT INTO `erp_productseries` VALUES ('c0ad111db2f245869eb730b20766d724','2026-02-18 08:50:50.260494','2026-02-18 08:50:50.260494','SER-P-001','Kaos Polos','M','Polos','');
/*!40000 ALTER TABLE `erp_productseries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_sale`
--

DROP TABLE IF EXISTS `erp_sale`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_sale` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `sale_date` date NOT NULL,
  `customer_name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `total_amount` decimal(12,2) NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `processed` tinyint(1) NOT NULL,
  `processed_at` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_sale`
--

LOCK TABLES `erp_sale` WRITE;
/*!40000 ALTER TABLE `erp_sale` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_sale` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_saleitem`
--

DROP TABLE IF EXISTS `erp_saleitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_saleitem` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `item_type` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` decimal(12,2) NOT NULL,
  `price` decimal(12,2) NOT NULL,
  `sale_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_saleitem_sale_id_7f9d7cbd_fk_erp_sale_id` (`sale_id`),
  CONSTRAINT `erp_saleitem_sale_id_7f9d7cbd_fk_erp_sale_id` FOREIGN KEY (`sale_id`) REFERENCES `erp_sale` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_saleitem`
--

LOCK TABLES `erp_saleitem` WRITE;
/*!40000 ALTER TABLE `erp_saleitem` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_saleitem` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_subcontractor`
--

DROP TABLE IF EXISTS `erp_subcontractor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_subcontractor` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `warehouse_id` (`warehouse_id`),
  CONSTRAINT `erp_subcontractor_warehouse_id_78cf2729_fk_erp_warehouse_id` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_subcontractor`
--

LOCK TABLES `erp_subcontractor` WRITE;
/*!40000 ALTER TABLE `erp_subcontractor` DISABLE KEYS */;
INSERT INTO `erp_subcontractor` VALUES ('5c4d611a86f843bc88dccc94d1d61695','2026-02-18 08:50:50.220017','2026-02-18 08:50:50.220017','Subkon A','5cb0d5a54645464e8d7c100a3763ba34');
/*!40000 ALTER TABLE `erp_subcontractor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_supplier`
--

DROP TABLE IF EXISTS `erp_supplier`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_supplier` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `address` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_supplier`
--

LOCK TABLES `erp_supplier` WRITE;
/*!40000 ALTER TABLE `erp_supplier` DISABLE KEYS */;
INSERT INTO `erp_supplier` VALUES ('1be821df35034535ac37aad290c85157','2026-02-18 08:50:50.224014','2026-02-18 08:50:50.224014','PT Kain Nusantara','','');
/*!40000 ALTER TABLE `erp_supplier` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_unbundlingtransaction`
--

DROP TABLE IF EXISTS `erp_unbundlingtransaction`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_unbundlingtransaction` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `qty` int unsigned NOT NULL,
  `transaction_date` date NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `bundle_stock_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_unbundlingtransa_bundle_stock_id_53ded0e3_fk_erp_bundl` (`bundle_stock_id`),
  KEY `erp_unbundlingtransa_warehouse_id_9c965e64_fk_erp_wareh` (`warehouse_id`),
  CONSTRAINT `erp_unbundlingtransa_bundle_stock_id_53ded0e3_fk_erp_bundl` FOREIGN KEY (`bundle_stock_id`) REFERENCES `erp_bundlestock` (`id`),
  CONSTRAINT `erp_unbundlingtransa_warehouse_id_9c965e64_fk_erp_wareh` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_unbundlingtransaction_chk_1` CHECK ((`qty` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_unbundlingtransaction`
--

LOCK TABLES `erp_unbundlingtransaction` WRITE;
/*!40000 ALTER TABLE `erp_unbundlingtransaction` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_unbundlingtransaction` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_warehouse`
--

DROP TABLE IF EXISTS `erp_warehouse`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_warehouse` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `type` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_warehouse`
--

LOCK TABLES `erp_warehouse` WRITE;
/*!40000 ALTER TABLE `erp_warehouse` DISABLE KEYS */;
INSERT INTO `erp_warehouse` VALUES ('495fd624de6c4c4d90d3f4a757a61108','2026-02-18 08:50:50.204360','2026-02-18 08:50:50.204360','Gudang WIP','WIP'),('5cb0d5a54645464e8d7c100a3763ba34','2026-02-18 08:50:50.215011','2026-02-18 08:50:50.215011','Subkon A','WIP'),('830897e3096a4592b652a4a4edba0a7d','2026-02-18 08:50:50.208359','2026-02-18 08:50:50.208359','Gudang FG','FG'),('a2003f0a1fcd44ac81c6f141d0039fe0','2026-02-18 08:50:50.211565','2026-02-18 08:50:50.211565','IN_TRANSIT','SYSTEM'),('effcbbd768c64b1999fa66420ff7c3f3','2026-02-18 08:50:50.200359','2026-02-18 08:50:50.200359','Gudang Kain','RAW');
/*!40000 ALTER TABLE `erp_warehouse` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_warehousestockledger`
--

DROP TABLE IF EXISTS `erp_warehousestockledger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_warehousestockledger` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `datetime` datetime(6) NOT NULL,
  `item_type` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty_in` decimal(12,2) NOT NULL,
  `qty_out` decimal(12,2) NOT NULL,
  `ref_type` varchar(60) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ref_id` char(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_warehousestockle_warehouse_id_c5bbb469_fk_erp_wareh` (`warehouse_id`),
  CONSTRAINT `erp_warehousestockle_warehouse_id_c5bbb469_fk_erp_wareh` FOREIGN KEY (`warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_warehousestockledger`
--

LOCK TABLES `erp_warehousestockledger` WRITE;
/*!40000 ALTER TABLE `erp_warehousestockledger` DISABLE KEYS */;
INSERT INTO `erp_warehousestockledger` VALUES ('20ae48b04a614eaba4426b42973d1499','2026-02-18 08:50:50.253617','2026-02-18 08:50:50.253617','2026-02-18 08:50:50.253617','FABRIC','33a959fb42f84ff8ab6a78396e1ad8bc',100.00,0.00,'SEED','33a959fb42f84ff8ab6a78396e1ad8bc','effcbbd768c64b1999fa66420ff7c3f3'),('4371b8d38e2748498477eb36734957db','2026-02-18 08:50:50.291874','2026-02-18 08:50:50.291874','2026-02-18 08:50:50.291874','MATERIAL','c036a92f1d9e4eb4bf3ae8a96ae30e83',20.00,0.00,'MATERIAL','49512210d90840df9d0e6516bef3dd51','effcbbd768c64b1999fa66420ff7c3f3');
/*!40000 ALTER TABLE `erp_warehousestockledger` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_warehousetransfer`
--

DROP TABLE IF EXISTS `erp_warehousetransfer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_warehousetransfer` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `status` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `sent_at` datetime(6) DEFAULT NULL,
  `received_at` datetime(6) DEFAULT NULL,
  `from_warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `to_warehouse_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `note` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_warehousetransfe_from_warehouse_id_ab921160_fk_erp_wareh` (`from_warehouse_id`),
  KEY `erp_warehousetransfe_to_warehouse_id_80dab289_fk_erp_wareh` (`to_warehouse_id`),
  CONSTRAINT `erp_warehousetransfe_from_warehouse_id_ab921160_fk_erp_wareh` FOREIGN KEY (`from_warehouse_id`) REFERENCES `erp_warehouse` (`id`),
  CONSTRAINT `erp_warehousetransfe_to_warehouse_id_80dab289_fk_erp_wareh` FOREIGN KEY (`to_warehouse_id`) REFERENCES `erp_warehouse` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_warehousetransfer`
--

LOCK TABLES `erp_warehousetransfer` WRITE;
/*!40000 ALTER TABLE `erp_warehousetransfer` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_warehousetransfer` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `erp_warehousetransferitem`
--

DROP TABLE IF EXISTS `erp_warehousetransferitem`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `erp_warehousetransferitem` (
  `id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `item_type` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `item_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `qty` decimal(12,2) NOT NULL,
  `transfer_id` char(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  KEY `erp_warehousetransfe_transfer_id_d7db4b0a_fk_erp_wareh` (`transfer_id`),
  CONSTRAINT `erp_warehousetransfe_transfer_id_d7db4b0a_fk_erp_wareh` FOREIGN KEY (`transfer_id`) REFERENCES `erp_warehousetransfer` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `erp_warehousetransferitem`
--

LOCK TABLES `erp_warehousetransferitem` WRITE;
/*!40000 ALTER TABLE `erp_warehousetransferitem` DISABLE KEYS */;
/*!40000 ALTER TABLE `erp_warehousetransferitem` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-02-18 15:53:45
