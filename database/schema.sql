-- ============================================================================
-- AI-Powered Construction Management and Intelligence System
-- MySQL 8.0+ Database Schema (13 Core Tables)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS construction_ai_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE construction_ai_db;

-- 1. users
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('admin', 'project_manager') NOT NULL DEFAULT 'project_manager',
  phone VARCHAR(30) NULL,
  department VARCHAR(100) NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. projects
CREATE TABLE IF NOT EXISTS projects (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_code VARCHAR(40) NOT NULL UNIQUE,
  name VARCHAR(180) NOT NULL,
  location VARCHAR(180) NOT NULL,
  building_type VARCHAR(80) NOT NULL,
  floors INT NOT NULL DEFAULT 1,
  area_sqft DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
  start_date DATE NOT NULL,
  expected_completion_date DATE NOT NULL,
  total_budget DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
  spent_budget DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
  manager_name VARCHAR(120) NOT NULL,
  manager_id INT NULL,
  status ENUM('Planned', 'Ongoing', 'Delayed', 'Completed', 'On Hold') NOT NULL DEFAULT 'Ongoing',
  progress_pct DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
  description TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_projects_manager FOREIGN KEY (manager_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 3. project_progress
CREATE TABLE IF NOT EXISTS project_progress (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NOT NULL,
  phase_name VARCHAR(140) NOT NULL,
  milestone_date DATE NULL,
  planned_progress DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
  actual_progress DECIMAL(5, 2) NOT NULL DEFAULT 0.00,
  completed_activities TEXT NULL,
  pending_activities TEXT NULL,
  remarks TEXT NULL,
  updated_by INT NULL,
  recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_progress_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
  CONSTRAINT fk_progress_user FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 4. materials
CREATE TABLE IF NOT EXISTS materials (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NULL,
  name VARCHAR(120) NOT NULL,
  category VARCHAR(80) NOT NULL,
  unit VARCHAR(40) NOT NULL,
  available_quantity DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
  used_quantity DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
  reorder_level DECIMAL(12, 2) NOT NULL DEFAULT 50.00,
  unit_price DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
  supplier VARCHAR(140) NULL,
  last_restocked DATE NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_materials_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 5. material_transactions
CREATE TABLE IF NOT EXISTS material_transactions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  material_id INT NOT NULL,
  project_id INT NULL,
  transaction_type ENUM('IN', 'OUT', 'ADJUSTMENT') NOT NULL,
  quantity DECIMAL(12, 2) NOT NULL,
  unit_cost DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
  total_cost DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
  reference_note VARCHAR(255) NULL,
  performed_by INT NULL,
  transaction_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_mat_tx_material FOREIGN KEY (material_id) REFERENCES materials(id) ON DELETE CASCADE,
  CONSTRAINT fk_mat_tx_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
  CONSTRAINT fk_mat_tx_user FOREIGN KEY (performed_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 6. workers
CREATE TABLE IF NOT EXISTS workers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  worker_code VARCHAR(40) NOT NULL UNIQUE,
  full_name VARCHAR(120) NOT NULL,
  category VARCHAR(80) NOT NULL,
  phone VARCHAR(30) NULL,
  daily_wage DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  availability_status ENUM('Available', 'Assigned', 'On Leave', 'Inactive') NOT NULL DEFAULT 'Available',
  assigned_project_id INT NULL,
  skill_level ENUM('Unskilled', 'Semi-Skilled', 'Skilled', 'Supervisor') NOT NULL DEFAULT 'Skilled',
  joined_date DATE NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_workers_project FOREIGN KEY (assigned_project_id) REFERENCES projects(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 7. attendance
CREATE TABLE IF NOT EXISTS attendance (
  id INT AUTO_INCREMENT PRIMARY KEY,
  worker_id INT NOT NULL,
  project_id INT NULL,
  attendance_date DATE NOT NULL,
  status ENUM('Present', 'Absent', 'Half-Day', 'Leave') NOT NULL DEFAULT 'Present',
  hours_worked DECIMAL(4, 2) NOT NULL DEFAULT 8.00,
  overtime_hours DECIMAL(4, 2) NOT NULL DEFAULT 0.00,
  wage_earned DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  notes VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_worker_date (worker_id, attendance_date),
  CONSTRAINT fk_attendance_worker FOREIGN KEY (worker_id) REFERENCES workers(id) ON DELETE CASCADE,
  CONSTRAINT fk_attendance_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 8. cost_estimations
CREATE TABLE IF NOT EXISTS cost_estimations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NULL,
  created_by INT NULL,
  building_area_sqft DECIMAL(12, 2) NOT NULL,
  floors INT NOT NULL,
  construction_type VARCHAR(80) NOT NULL,
  cement_qty DECIMAL(12, 2) NOT NULL,
  cement_rate DECIMAL(10, 2) NOT NULL,
  steel_qty DECIMAL(12, 2) NOT NULL,
  steel_rate DECIMAL(10, 2) NOT NULL,
  sand_qty DECIMAL(12, 2) NOT NULL,
  sand_rate DECIMAL(10, 2) NOT NULL,
  cement_cost DECIMAL(15, 2) NOT NULL,
  steel_cost DECIMAL(15, 2) NOT NULL,
  sand_cost DECIMAL(15, 2) NOT NULL,
  labour_cost DECIMAL(15, 2) NOT NULL,
  other_expenses DECIMAL(15, 2) NOT NULL,
  total_estimated_cost DECIMAL(15, 2) NOT NULL,
  breakdown_json JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_cost_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
  CONSTRAINT fk_cost_user FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 9. delay_predictions
CREATE TABLE IF NOT EXISTS delay_predictions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NULL,
  created_by INT NULL,
  planned_duration_days INT NOT NULL,
  current_progress_pct DECIMAL(5, 2) NOT NULL,
  elapsed_days INT NOT NULL DEFAULT 0,
  labour_availability VARCHAR(40) NOT NULL,
  material_availability VARCHAR(40) NOT NULL,
  weather_condition VARCHAR(60) NOT NULL,
  project_complexity VARCHAR(40) NOT NULL,
  risk_level ENUM('Low', 'Medium', 'High') NOT NULL,
  risk_score DECIMAL(5, 2) NOT NULL,
  estimated_delay_days INT NOT NULL DEFAULT 0,
  factors_json JSON NULL,
  recommendations_json JSON NULL,
  model_mode VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_delay_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL,
  CONSTRAINT fk_delay_user FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- 10. uploaded_documents
CREATE TABLE IF NOT EXISTS uploaded_documents (
  