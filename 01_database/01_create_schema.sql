-- ============================================================
-- ENTERPRISE BUSINESS COMMAND CENTER (EBCC)
-- Script 01: Create Database Schema
-- Author: EBCC Data Architecture Team
-- Version: 1.0.0
-- ============================================================

DROP DATABASE IF EXISTS ebcc_db;
CREATE DATABASE ebcc_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE ebcc_db;

SET FOREIGN_KEY_CHECKS = 0;
SET SQL_MODE = 'STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
