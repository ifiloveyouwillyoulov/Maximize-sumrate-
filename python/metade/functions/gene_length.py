"""Gene length = K(S+M) + K. For K=10, S=1, M=10 that is 120.

Mirror of matlab/functions/gene_length.m"""

def gene_length(num_sats, num_aps, num_ues):
    return num_ues * (num_sats + num_aps) + num_ues
