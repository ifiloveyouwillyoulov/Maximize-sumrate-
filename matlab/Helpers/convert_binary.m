function binary_vector = convert_binary(real_vector)
% Converts a real-valued vector to a binary vector using a threshold of 0.5

% Inputs:
% real_vector = A vector of real numbers in the range [0, 1]

% Outputs:
% binary_vector = A binary vector where values >= 0.5 are set to 1 and values < 0.5 are set to 0

binary_vector = real_vector >= 0.5;
end