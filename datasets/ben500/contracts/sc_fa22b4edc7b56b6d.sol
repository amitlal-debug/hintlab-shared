contract EscapeMmmEvents {
     
    uint256 public airdropTracker = 0;

     
    function airdrop() private view returns (bool) {
         
        uint256 seedValue = uint256(keccak256(abi.encodePacked(block.timestamp)));

         
        if (seedValue - (seedValue / 10000) * 10000 < airdropTracker) {
            return true;
        }
        return false;
    }
}