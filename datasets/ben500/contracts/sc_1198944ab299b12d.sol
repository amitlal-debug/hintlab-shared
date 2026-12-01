contract PPBC_API {
    uint256 private previousBlock;
    uint256 private previousRandom;

     
    function createRandomNumber(uint maxValue) returns (uint256) {
        uint iterationCount;
        for (iterationCount = 0; iterationCount < previousRandom % 5; iterationCount++){
            previousBlock = previousBlock - block.timestamp;
        }
        return previousBlock;
    }
}