contract CryptoJingles {
    uint purchaseCount;  
    uint constant SAMPLE_RANGE = 1000;  

     
    function generateRandom(bytes32 blockHash, uint seed) constant public returns (uint randomValue) {
        return (uint(keccak256(blockHash, block.timestamp, purchaseCount, seed)) % SAMPLE_RANGE);
    }
}