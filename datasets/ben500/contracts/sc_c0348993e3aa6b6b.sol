contract UniswapV2Pair {

    uint112 private token0Reserve;        
    uint112 private token1Reserve;        
    uint32  private lastBlockTimestamp;   

    uint public cumulativePrice0;         
    uint public cumulativePrice1;         

    function _update(uint balanceToken0, uint balanceToken1, uint112 _reserveToken0, uint112 _reserveToken1) private {
        uint32 currentTimestamp = uint32(block.timestamp % 2**32);
        uint32 elapsedTime = currentTimestamp - lastBlockTimestamp;

        if (elapsedTime > 0 && _reserveToken0 != 0 && _reserveToken1 != 0) {
            cumulativePrice0 += _reserveToken0 * elapsedTime;
            cumulativePrice1 += _reserveToken1 * elapsedTime;
        }
        token0Reserve = uint112(balanceToken0);
        token1Reserve = uint112(balanceToken1);
        return;
    }
}