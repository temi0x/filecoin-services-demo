#!/usr/bin/env python3
"""
Diabetes Prediction Model Training - IPFS Integration

This script fetches diabetes patient datasets directly from IPFS using CID
and trains basic ML models without heavy dependencies.

Author: ETH Nigeria Workshop
"""

import json
import sys
import urllib.request
import urllib.error
from datetime import datetime
import random

# Configuration
IPFS_GATEWAY_URLS = [
    "https://ipfs.io/ipfs/",
    "https://gateway.pinata.cloud/ipfs/",
    "https://cloudflare-ipfs.com/ipfs/",
    "https://dweb.link/ipfs/",
    "https://4everland.io/ipfs/"
]

SAMPLE_SIZE = 100  # Used for sample data generation when IPFS fails


def fetch_dataset_from_ipfs(cid, max_retries=3):
    """Fetch diabetes dataset from IPFS using CID with fallback gateways"""
    if not cid or cid == "QmYourDatasetCIDHere":
        print("❌ No valid CID provided. Please upload a dataset and provide the CID.")
        print("   Example: python train_model.py QmActualDatasetCID")
        return None
    
    print(f"🔄 Fetching dataset from IPFS...")
    print(f"📋 CID: {cid}")
    
    for attempt in range(max_retries):
        for i, gateway_url in enumerate(IPFS_GATEWAY_URLS):
            try:
                url = f"{gateway_url}{cid}"
                print(f"   Trying gateway {i+1}/{len(IPFS_GATEWAY_URLS)}: {gateway_url}")
                
                # Add headers to appear as a regular browser request
                request = urllib.request.Request(
                    url,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (compatible; Dataset-Fetcher/1.0)',
                        'Accept': 'application/json, text/plain, */*'
                    }
                )
                
                with urllib.request.urlopen(request, timeout=30) as response:
                    print(f"✅ Successfully connected to {gateway_url}")
                    data = json.loads(response.read().decode())
                    
                    # Validate dataset structure
                    if validate_dataset_structure(data):
                        print(f"✅ Dataset validation successful")
                        return data
                    else:
                        print(f"❌ Invalid dataset structure from {gateway_url}")
                        continue
                        
            except urllib.error.HTTPError as e:
                print(f"   ❌ HTTP Error {e.code}: {e.reason}")
                continue
            except urllib.error.URLError as e:
                print(f"   ❌ Connection failed: {e.reason}")
                continue
            except json.JSONDecodeError:
                print(f"   ❌ Invalid JSON response from {gateway_url}")
                continue
            except Exception as e:
                print(f"   ❌ Unexpected error: {e}")
                continue
        
        if attempt < max_retries - 1:
            print(f"   🔄 Retrying... (attempt {attempt + 2}/{max_retries})")
    
    print("❌ Failed to fetch dataset from all IPFS gateways")
    return None


def validate_dataset_structure(data):
    """Validate that the fetched data has the expected structure"""
    try:
        # Check if it's a complete dataset with metadata
        if isinstance(data, dict) and 'data' in data and 'metadata' in data:
            dataset = data['data']
        elif isinstance(data, list):
            # Direct array of patient records
            dataset = data
        else:
            return False
        
        if not dataset or len(dataset) == 0:
            return False
        
        # Validate first record structure
        sample_record = dataset[0]
        required_fields = ['age', 'bmi', 'bloodGlucose', 'hba1c', 'diabetesType']
        
        for field in required_fields:
            if field not in sample_record:
                print(f"❌ Missing required field: {field}")
                return False
        
        print(f"📊 Validated dataset with {len(dataset)} records")
        return True
        
    except Exception as e:
        print(f"❌ Dataset validation error: {e}")
        return False


def extract_patient_data(data):
    """Extract and normalize patient data from IPFS dataset"""
    try:
        # Handle both wrapped and direct dataset formats
        if isinstance(data, dict) and 'data' in data:
            patient_records = data['data']
            metadata = data.get('metadata', {})
            print(f"📋 Dataset metadata: {metadata.get('title', 'Unknown')}")
            print(f"📅 Generated: {metadata.get('generatedAt', 'Unknown')}")
        else:
            patient_records = data
        
        normalized_data = []
        
        for record in patient_records:
            # Normalize field names to match our analysis functions
            normalized_record = {
                'patientId': record.get('patientId', f"PAT-{len(normalized_data):06d}"),
                'age': record.get('age', 0),
                'gender': record.get('gender', 'unknown'),
                'bmi': record.get('bmi', 0),
                'bloodPressureSystolic': record.get('bloodPressure', {}).get('systolic', 
                                                   record.get('bloodPressureSystolic', 120)),
                'bloodPressureDiastolic': record.get('bloodPressure', {}).get('diastolic',
                                                    record.get('bloodPressureDiastolic', 80)),
                'glucoseLevel': record.get('bloodGlucose', record.get('glucoseLevel', 100)),
                'hba1c': record.get('hba1c', 5.0),
                'cholesterolTotal': record.get('cholesterol', {}).get('total',
                                             record.get('cholesterolTotal', 200)),
                'hdlCholesterol': record.get('cholesterol', {}).get('hdl',
                                           record.get('hdlCholesterol', 50)),
                'ldlCholesterol': record.get('cholesterol', {}).get('ldl',
                                           record.get('ldlCholesterol', 100)),
                'smokingStatus': record.get('lifestyle', {}).get('smokingStatus',
                                          record.get('smokingStatus', 'never')),
                'exerciseHoursPerWeek': record.get('lifestyle', {}).get('exerciseFrequency',
                                                 record.get('exerciseHoursPerWeek', 3)),
                'diabetesType': record.get('diabetesType', 'none'),
                'familyHistory': record.get('familyHistory', False),
                'medications': record.get('medications', []),
                'complications': record.get('complications', []),
                'timestamp': record.get('timestamp', datetime.now().isoformat())
            }
            normalized_data.append(normalized_record)
        
        print(f"✅ Normalized {len(normalized_data)} patient records")
        return normalized_data
        
    except Exception as e:
        print(f"❌ Error extracting patient data: {e}")
        return []


def create_sample_data(sample_size):
    """Create sample diabetes patient data for demo purposes"""
    print(f"🔄 Generating {sample_size} sample patient records...")
    
    sample_data = []
    diabetes_types = ['none', 'type1', 'type2', 'gestational']
    genders = ['male', 'female']
    smoking_statuses = ['never', 'former', 'current']
    
    for i in range(sample_size):
        # Generate realistic correlated data
        age = random.randint(18, 80)
        is_diabetic = random.random() < 0.15  # 15% diabetes rate
        
        if is_diabetic:
            diabetes_type = random.choice(['type1', 'type2'])
            glucose_base = random.randint(140, 250)
            hba1c_base = random.uniform(7.0, 11.0)
            bmi_adjustment = random.uniform(1.1, 1.4)
        else:
            diabetes_type = 'none'
            glucose_base = random.randint(70, 125)
            hba1c_base = random.uniform(4.5, 6.0)
            bmi_adjustment = 1.0
        
        base_bmi = random.uniform(18.5, 30.0)
        bmi = base_bmi * bmi_adjustment
        
        patient = {
            'patientId': f'PAT-{i:06d}',
            'age': age,
            'gender': random.choice(genders),
            'bmi': round(bmi, 1),
            'bloodPressureSystolic': random.randint(110, 160),
            'bloodPressureDiastolic': random.randint(70, 100),
            'glucoseLevel': glucose_base,
            'hba1c': round(hba1c_base, 1),
            'cholesterolTotal': random.randint(150, 280),
            'hdlCholesterol': random.randint(30, 80),
            'ldlCholesterol': random.randint(80, 200),
            'smokingStatus': random.choice(smoking_statuses),
            'exerciseHoursPerWeek': random.randint(0, 10),
            'diabetesType': diabetes_type,
            'familyHistory': random.random() < 0.3,
            'medications': [],
            'complications': [],
            'timestamp': datetime.now().isoformat()
        }
        sample_data.append(patient)
    
    print(f"✅ Generated {len(sample_data)} sample records")
    return sample_data


def fetch_training_data(cid=None):
    """Fetch diabetes patient data from IPFS using CID or create sample data"""
    if cid and cid != "QmYourDatasetCIDHere":
        # Fetch from IPFS
        ipfs_data = fetch_dataset_from_ipfs(cid)
        if ipfs_data:
            return extract_patient_data(ipfs_data)
        else:
            print("⚠️ IPFS fetch failed, falling back to sample data...")
            return create_sample_data(SAMPLE_SIZE)
    else:
        print("📊 No CID provided, using sample data for demo...")
        return create_sample_data(SAMPLE_SIZE)


def analyze_data(patient_data):
    """Analyze the diabetes patient dataset"""
    total_patients = len(patient_data)
    
    # Count diabetes types
    diabetes_counts = {'none': 0, 'type1': 0, 'type2': 0, 'gestational': 0}
    high_risk_count = 0
    
    for patient in patient_data:
        diabetes_type = patient.get('diabetesType', 'none')
        diabetes_counts[diabetes_type] = diabetes_counts.get(diabetes_type, 0) + 1
        
        # High risk factors: BMI > 30, glucose > 125, age > 45
        if (patient.get('bmi', 0) > 30 or 
            patient.get('glucoseLevel', 0) > 125 or 
            patient.get('age', 0) > 45):
            high_risk_count += 1
    
    analysis = {
        'total_patients': total_patients,
        'diabetes_distribution': diabetes_counts,
        'high_risk_patients': high_risk_count,
        'high_risk_percentage': (high_risk_count / total_patients) * 100 if total_patients > 0 else 0
    }
    
    return analysis


def simple_prediction_rules(patient_data):
    """Apply simple rule-based prediction model"""
    predictions = []
    correct_predictions = 0
    
    for patient in patient_data:
        # Simple rule-based prediction
        risk_score = 0
        
        # Age factor
        if patient.get('age', 0) > 45:
            risk_score += 2
        
        # BMI factor
        if patient.get('bmi', 0) > 30:
            risk_score += 2
        elif patient.get('bmi', 0) > 25:
            risk_score += 1
        
        # Glucose factor
        if patient.get('glucoseLevel', 0) > 125:
            risk_score += 3
        elif patient.get('glucoseLevel', 0) > 100:
            risk_score += 1
        
        # HbA1c factor
        if patient.get('hba1c', 0) > 6.5:
            risk_score += 3
        elif patient.get('hba1c', 0) > 5.7:
            risk_score += 1
        
        # Family history
        if patient.get('familyHistory', False):
            risk_score += 1
        
        # Predict based on risk score
        predicted_diabetes = 'type2' if risk_score >= 5 else 'none'
        actual_diabetes = patient.get('diabetesType', 'none')
        
        # Simplify actual for comparison (type1 -> type2 for this simple model)
        actual_simplified = 'type2' if actual_diabetes in ['type1', 'type2'] else 'none'
        
        is_correct = predicted_diabetes == actual_simplified
        if is_correct:
            correct_predictions += 1
        
        prediction = {
            'patient_id': patient.get('patientId', 'Unknown'),
            'predicted': predicted_diabetes,
            'actual': actual_diabetes,
            'correct': is_correct,
            'risk_score': risk_score
        }
        predictions.append(prediction)
    
    accuracy = (correct_predictions / len(patient_data)) * 100 if patient_data else 0
    
    return {
        'predictions': predictions[:10],  # Show first 10 for sample
        'accuracy': accuracy,
        'correct_predictions': correct_predictions,
        'total_predictions': len(patient_data)
    }


def save_results(analysis, prediction_results):
    """Save analysis and prediction results to JSON file"""
    try:
        results = {
            'training_timestamp': datetime.now().isoformat(),
            'data_analysis': analysis,
            'prediction_results': prediction_results,
            'model_type': 'rule-based-classifier',
            'notes': 'Simple demo without heavy ML dependencies'
        }
        
        with open('data/training_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        print("✅ Results saved to data/training_results.json")
        return True
        
    except Exception as e:
        print(f"❌ Error saving results: {e}")
        return False


def main():
    """Main function to train diabetes prediction model with IPFS data"""
    print("=== Diabetes Prediction Model Training ===")
    print("🧬 IPFS-powered decentralized machine learning")
    
    # Get CID from command line argument or use default for demo
    cid = sys.argv[1] if len(sys.argv) > 1 else None
    
    if not cid:
        print("\n💡 Usage: python train_model.py <IPFS_CID>")
        print("   Example: python train_model.py QmYourDatasetCIDHere")
        print("   Running with sample data for demonstration...\n")
    
    # Fetch training data from IPFS or create sample data
    data = fetch_training_data(cid)
    
    if not data:
        print("❌ No training data available. Exiting.")
        return
    
    print(f"📊 Dataset size: {len(data)} patients")
    
    # Analyze data
    analysis = analyze_data(data)
    
    print("\n📋 Dataset Analysis:")
    print(f"   Total patients: {analysis['total_patients']}")
    print(f"   Diabetes distribution: {analysis['diabetes_distribution']}")
    print(f"   High-risk patients: {analysis['high_risk_patients']} ({analysis['high_risk_percentage']:.1f}%)")
    
    # Apply simple prediction model
    prediction_results = simple_prediction_rules(data)
    
    print("\n" + "=" * 50)
    print("🎯 PREDICTION RESULTS")
    print("=" * 50)
    print(f"🏆 Model Accuracy: {prediction_results['accuracy']:.1f}%")
    print(f"✅ Correct predictions: {prediction_results['correct_predictions']}/{prediction_results['total_predictions']}")
    
    print("\n📝 Sample Predictions:")
    for pred in prediction_results['predictions']:
        status = "✅" if pred['correct'] else "❌"
        print(f"   {status} {pred['patient_id']}: {pred['predicted']} (actual: {pred['actual']})")
    
    # Save results
    save_results(analysis, prediction_results)
    
    print("\n🎉 Training completed successfully!")
    if cid:
        print(f"📋 Dataset IPFS CID: {cid}")
    print("💡 Next steps:")
    print("   1. Review prediction accuracy and rules")
    print("   2. Generate more training data using the dataset generator")
    print("   3. Upload datasets to IPFS via fs-upload-dapp")
    print("   4. Train with larger IPFS-hosted datasets for better accuracy")


if __name__ == "__main__":
    main()
