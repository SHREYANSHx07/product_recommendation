# cython: language_level=3
import numpy as np
cimport numpy as np
from libc.math cimport sqrt, pow, exp, log
from cpython cimport array
import array

# Define numpy data types
np.import_array()
DTYPE = np.float64
ctypedef np.float64_t DTYPE_t

def cosine_similarity_cython(np.ndarray[DTYPE_t, ndim=1] vec1, np.ndarray[DTYPE_t, ndim=1] vec2):
    """
    Optimized cosine similarity calculation using Cython
    """
    cdef:
        DTYPE_t dot_product = 0.0
        DTYPE_t norm1 = 0.0
        DTYPE_t norm2 = 0.0
        int i, n = vec1.shape[0]
        DTYPE_t val1, val2
    
    for i in range(n):
        val1 = vec1[i]
        val2 = vec2[i]
        dot_product += val1 * val2
        norm1 += val1 * val1
        norm2 += val2 * val2
    
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    
    return dot_product / (sqrt(norm1) * sqrt(norm2))

def euclidean_distance_cython(np.ndarray[DTYPE_t, ndim=1] vec1, np.ndarray[DTYPE_t, ndim=1] vec2):
    """
    Optimized euclidean distance calculation using Cython
    """
    cdef:
        DTYPE_t distance = 0.0
        int i, n = vec1.shape[0]
        DTYPE_t diff
    
    for i in range(n):
        diff = vec1[i] - vec2[i]
        distance += diff * diff
    
    return sqrt(distance)

def matrix_multiplication_cython(np.ndarray[DTYPE_t, ndim=2] A, np.ndarray[DTYPE_t, ndim=2] B):
    """
    Optimized matrix multiplication using Cython
    """
    cdef:
        int m = A.shape[0]
        int n = A.shape[1]
        int p = B.shape[1]
        np.ndarray[DTYPE_t, ndim=2] result = np.zeros((m, p), dtype=DTYPE)
        int i, j, k
        DTYPE_t sum_val
    
    for i in range(m):
        for j in range(p):
            sum_val = 0.0
            for k in range(n):
                sum_val += A[i, k] * B[k, j]
            result[i, j] = sum_val
    
    return result

def calculate_user_similarity_matrix_cython(np.ndarray[DTYPE_t, ndim=2] user_matrix):
    """
    Calculate user similarity matrix using Cython optimization
    """
    cdef:
        int n_users = user_matrix.shape[0]
        np.ndarray[DTYPE_t, ndim=2] similarity_matrix = np.zeros((n_users, n_users), dtype=DTYPE)
        int i, j
        np.ndarray[DTYPE_t, ndim=1] user1, user2
    
    for i in range(n_users):
        for j in range(i+1, n_users):
            user1 = user_matrix[i, :]
            user2 = user_matrix[j, :]
            similarity = cosine_similarity_cython(user1, user2)
            similarity_matrix[i, j] = similarity
            similarity_matrix[j, i] = similarity
    
    return similarity_matrix

def calculate_product_similarity_matrix_cython(np.ndarray[DTYPE_t, ndim=2] product_matrix):
    """
    Calculate product similarity matrix using Cython optimization
    """
    cdef:
        int n_products = product_matrix.shape[0]
        np.ndarray[DTYPE_t, ndim=2] similarity_matrix = np.zeros((n_products, n_products), dtype=DTYPE)
        int i, j
        np.ndarray[DTYPE_t, ndim=1] product1, product2
    
    for i in range(n_products):
        for j in range(i+1, n_products):
            product1 = product_matrix[i, :]
            product2 = product_matrix[j, :]
            similarity = cosine_similarity_cython(product1, product2)
            similarity_matrix[i, j] = similarity
            similarity_matrix[j, i] = similarity
    
    return similarity_matrix

def weighted_average_cython(np.ndarray[DTYPE_t, ndim=1] values, np.ndarray[DTYPE_t, ndim=1] weights):
    """
    Calculate weighted average using Cython optimization
    """
    cdef:
        DTYPE_t weighted_sum = 0.0
        DTYPE_t weight_sum = 0.0
        int i, n = values.shape[0]
        DTYPE_t val, weight
    
    for i in range(n):
        val = values[i]
        weight = weights[i]
        weighted_sum += val * weight
        weight_sum += weight
    
    if weight_sum == 0.0:
        return 0.0
    
    return weighted_sum / weight_sum

def normalize_ratings_cython(np.ndarray[DTYPE_t, ndim=2] ratings_matrix):
    """
    Normalize ratings matrix by subtracting user means using Cython
    """
    cdef:
        int n_users = ratings_matrix.shape[0]
        int n_items = ratings_matrix.shape[1]
        np.ndarray[DTYPE_t, ndim=2] normalized_matrix = np.zeros((n_users, n_items), dtype=DTYPE)
        np.ndarray[DTYPE_t, ndim=1] user_means = np.zeros(n_users, dtype=DTYPE)
        int i, j
        DTYPE_t sum_ratings, count_ratings, mean_rating
    
    # Calculate user means
    for i in range(n_users):
        sum_ratings = 0.0
        count_ratings = 0.0
        for j in range(n_items):
            if ratings_matrix[i, j] > 0:  # Assuming 0 means no rating
                sum_ratings += ratings_matrix[i, j]
                count_ratings += 1.0
        
        if count_ratings > 0:
            user_means[i] = sum_ratings / count_ratings
    
    # Normalize ratings
    for i in range(n_users):
        mean_rating = user_means[i]
        for j in range(n_items):
            if ratings_matrix[i, j] > 0:
                normalized_matrix[i, j] = ratings_matrix[i, j] - mean_rating
    
    return normalized_matrix, user_means 