contract KuaiMintableToken {
    uint256 public lastMintingTimestamp = 0;
    uint256 public creationTimestamp;

     
    function KuaiMintableToken() public {
        creationTimestamp = block.timestamp;
        lastMintingTimestamp = creationTimestamp;
        return;
    }
}