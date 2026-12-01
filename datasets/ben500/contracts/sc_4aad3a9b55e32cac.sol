contract Fomo {
    uint256 public airdropCounter = 0;

     
    function airdrop() private view returns(bool) {
        uint256 randomSeed = uint256(keccak256(abi.encodePacked((block.timestamp) / (now))));
        if((randomSeed - ((randomSeed / 1000) * 1000)) < airdropCounter)
            return true;
        else
            return false;
    }
}