function L = gene_length(num_sats, num_aps, num_ues)
% Gene length = K(S+M) + K. For K=10, S=1, M=10 that is 120.
L = num_ues*(num_sats + num_aps) + num_ues;
end
