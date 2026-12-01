contract RandomApi {
    uint64 private randomSeed = 0;

     
    function random256() public returns (uint256 result) {
        uint256 randomValue = uint256(
            keccak256(
                keccak256(
                    block.blockhash(block.number - 1),
                    randomSeed
                ),
                block.timestamp
            )
        );
        randomSeed = uint64(randomValue);
        return randomValue;
    }
}