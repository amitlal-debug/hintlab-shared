contract Variation {
    uint256 public seedValue;   

     
    function random() internal returns(uint256) {
        uint256 generatedValue = uint256(keccak256(block.timestamp, uint256(seedValue * block.difficulty)));   
        seedValue = uint256(generatedValue * block.number);   
        return seedValue;
    }
}