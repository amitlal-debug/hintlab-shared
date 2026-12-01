contract KuaiMintableToken {
    uint256 public lastMintTimestamp = 0;
    uint256 public creationTimestamp;

    function KuaiMintableToken() public {
        creationTimestamp = block.timestamp;
        lastMintTimestamp = creationTimestamp;
        return;
    }
}