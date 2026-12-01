contract TeamToken {

    uint64 public matchTimestamp;

     
    function test() payable public {
        if (matchTimestamp > 1514764800) {
            require(matchTimestamp > block.timestamp);
        }
        return;
    }
}